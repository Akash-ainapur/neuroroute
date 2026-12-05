"""Model calls: the only module that talks to Bedrock.

- mock mode: fake answers with realistic latency, so the workflow runs without AWS.
- live mode: Bedrock Converse API + disk cache + concurrency limit + backoff on throttling.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import os
import random
import subprocess
import time

from neuroroute import config
from neuroroute.contracts import StepResult

_semaphore = asyncio.Semaphore(config.MAX_CONCURRENCY)
_client = None


def _cost(model_id: str, in_tok: int, out_tok: int) -> float:
    p_in, p_out = config.PRICES.get(model_id, (0.0, 0.0))
    return (in_tok * p_in + out_tok * p_out) / 1_000_000


def _cache_key(model_id: str, prompt: str, system: str, temperature: float, max_tokens: int, sample: int = 0) -> str:
    # sample > 0 marks an independent draw; without it, repeated samples would come back identical from cache.
    # sample 0 keeps the original key so existing cache entries stay valid.
    parts = [model_id, prompt, system, temperature, max_tokens] + ([sample] if sample else [])
    raw = json.dumps(parts)
    return hashlib.sha256(raw.encode()).hexdigest()


def _get_client():
    """boto3 client. Falls back to `aws configure export-credentials` for `aws login` sessions,
    which older boto3 versions cannot read on their own."""
    global _client
    if _client is not None:
        return _client
    import boto3

    session = boto3.Session(profile_name=config.AWS_PROFILE, region_name=config.AWS_REGION)
    try:
        creds_ok = session.get_credentials() is not None
    except Exception:
        creds_ok = False
    if not creds_ok:
        out = subprocess.run(
            ["aws", "configure", "export-credentials", "--profile", config.AWS_PROFILE, "--format", "process"],
            capture_output=True, text=True, timeout=30,
        )
        if out.returncode != 0:
            raise RuntimeError(f"No AWS credentials. Run `aws login --profile {config.AWS_PROFILE}`. ({out.stderr.strip()})")
        c = json.loads(out.stdout)
        session = boto3.Session(
            aws_access_key_id=c["AccessKeyId"], aws_secret_access_key=c["SecretAccessKey"],
            aws_session_token=c.get("SessionToken"), region_name=config.AWS_REGION,
        )
    _client = session.client("bedrock-runtime")
    return _client


def _reset_client() -> None:
    global _client
    _client = None


def _embed_sync(text: str) -> list[float]:
    body = json.dumps({"inputText": text[:8000], "dimensions": config.EMBED_DIM, "normalize": True})
    for attempt in range(5):
        try:
            r = _get_client().invoke_model(modelId=config.EMBED_MODEL, body=body)
            return json.loads(r["body"].read())["embedding"]
        except Exception as e:
            if "ExpiredToken" in str(e) and attempt < 4:
                _reset_client()
                continue
            if "Throttl" in str(e) and attempt < 4:
                time.sleep(2 ** attempt + random.random())
                continue
            raise


async def embed(text: str) -> list[float]:
    return await asyncio.to_thread(_embed_sync, text)


async def warm() -> None:
    """Build the client (credential fetch takes several seconds) before any timer starts."""
    if config.MODE == "live" and _client is None:
        await asyncio.to_thread(_get_client)


async def _mock_call(role: str, model_id: str, prompt: str, system: str) -> tuple[str, int, int]:
    await asyncio.sleep(config.MOCK_LATENCY_S.get(role, 0.2) * random.uniform(0.8, 1.2))
    if system.startswith("VERIFIER"):
        text = "PASS"
    else:
        text = f"[mock {role} / {model_id.split('.')[1]}] answer to: {prompt[-120:].strip()}"
    return text, max(1, len(prompt) // 4), max(1, len(text) // 4)


def _live_call_sync(model_id: str, prompt: str, system: str, temperature: float, max_tokens: int):
    client = _get_client()
    kwargs = dict(
        modelId=model_id,
        messages=[{"role": "user", "content": [{"text": prompt}]}],
        inferenceConfig={"maxTokens": max_tokens, "temperature": temperature},
    )
    if system:
        kwargs["system"] = [{"text": system}]
    resp = client.converse(**kwargs)
    text = "".join(b.get("text", "") for b in resp["output"]["message"]["content"])
    usage = resp.get("usage", {})
    return text, usage.get("inputTokens", 0), usage.get("outputTokens", 0)


async def call(role: str, prompt: str, *, step_id: str = "", op: str = "llm", system: str = "",
               temperature: float = 0.0, max_tokens: int = config.MAX_TOKENS, sample: int = 0) -> StepResult:
    model_id = config.MODELS[role]
    t0 = time.perf_counter()

    if config.MODE == "mock":
        text, in_tok, out_tok = await _mock_call(role, model_id, prompt, system)
        return StepResult(step_id, op, text, model_id, in_tok, out_tok,
                          _cost(model_id, in_tok, out_tok), (time.perf_counter() - t0) * 1000)

    key = _cache_key(model_id, prompt, system, temperature, max_tokens, sample)
    cache_file = config.CACHE_DIR / f"{key}.json"
    if cache_file.exists() and os.getenv("NEUROROUTE_NO_CACHE") != "1":
        c = json.loads(cache_file.read_text(encoding="utf-8"))
        return StepResult(step_id, op, c["text"], model_id, c["in"], c["out"],
                          _cost(model_id, c["in"], c["out"]), c.get("ms", (time.perf_counter() - t0) * 1000),
                          cached=True)   # latency of the original live call, so reruns stay comparable

    async with _semaphore:
        delay = 1.0
        for attempt in range(8):
            t0 = time.perf_counter()      # latency = the successful attempt only (no queueing, no backoff)
            try:
                text, in_tok, out_tok = await asyncio.to_thread(
                    _live_call_sync, model_id, prompt, system, temperature, max_tokens)
                break
            except Exception as e:  # throttling → back off; anything else → report as step error
                if "ExpiredToken" in str(e) and attempt < 7:
                    _reset_client()           # short-lived credentials: fetch fresh ones and retry
                    continue
                if "Throttl" in type(e).__name__ or "Throttl" in str(e):
                    await asyncio.sleep(delay + random.random())
                    delay *= 2
                    continue
                return StepResult(step_id, op, "", model_id, latency_ms=(time.perf_counter() - t0) * 1000,
                                  error=f"{type(e).__name__}: {e}")
        else:
            return StepResult(step_id, op, "", model_id, error="Throttled after 8 retries")

    config.CACHE_DIR.mkdir(parents=True, exist_ok=True)
    ms = (time.perf_counter() - t0) * 1000
    cache_file.write_text(json.dumps({"text": text, "in": in_tok, "out": out_tok, "ms": ms}), encoding="utf-8")
    return StepResult(step_id, op, text, model_id, in_tok, out_tok, _cost(model_id, in_tok, out_tok), ms)
