"""Day 1 smoke test: can we call every model in the ladder? Prints latency, tokens and errors.

  aws login --profile reportgen        (or set NEUROROUTE_AWS_PROFILE)
  python scripts/check_bedrock.py
"""
import asyncio
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["NEUROROUTE_MODE"] = "live"

from neuroroute import config  # noqa: E402
from neuroroute.providers import bedrock  # noqa: E402


async def main() -> None:
    print(f"profile={config.AWS_PROFILE} region={config.AWS_REGION}\n")
    for role, model_id in config.MODELS.items():
        r = await bedrock.call(role, "Reply with the single word: pong", max_tokens=10)
        status = f"ERROR {r.error}" if r.error else f"OK '{r.output.strip()[:20]}'"
        print(f"{role:7} {model_id:48} {r.latency_ms:7.0f} ms  in={r.input_tokens} out={r.output_tokens}  {status}")
    print("\nIf a model errors with an 'on-demand throughput isn't supported' message, use its "
          "cross-region inference profile ID (e.g. prefix 'apac.' or 'au.') in neuroroute/config.py.")


if __name__ == "__main__":
    asyncio.run(main())
