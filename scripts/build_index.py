"""Chunk every file in data/docs and embed it with Titan. Writes data/index/{chunks.json, vectors.npy}.

  python scripts/build_index.py
"""
import asyncio
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
os.environ["NEUROROUTE_MODE"] = "live"

import numpy as np  # noqa: E402

from neuroroute import config  # noqa: E402
from neuroroute.providers import bedrock  # noqa: E402


def chunk(text: str) -> list[str]:
    # Short lines include table headers, periods, units and numeric rows.
    # Dropping them destroys the evidence needed for financial questions.
    paras = [p.strip() for p in re.split(r"\n+", text) if p.strip()]
    out, cur = [], ""
    for p in paras:
        if cur and len(cur) + len(p) > config.CHUNK_CHARS:
            out.append(cur)
            cur = cur[-config.CHUNK_OVERLAP:] + "\n" + p
        else:
            cur = (cur + "\n" + p).strip()
        while len(cur) > config.CHUNK_CHARS * 2:
            out.append(cur[:config.CHUNK_CHARS])
            cur = cur[config.CHUNK_CHARS - config.CHUNK_OVERLAP:]
    if cur:
        out.append(cur)
    return out


async def main() -> None:
    chunks = []
    for f in sorted(config.DOCS_DIR.glob("*.txt")):
        for i, c in enumerate(chunk(f.read_text(encoding="utf-8"))):
            chunks.append({"doc": f.stem, "n": i, "text": c})
    print(f"{len(chunks)} chunks from {len(list(config.DOCS_DIR.glob('*.txt')))} documents", flush=True)
    await bedrock.warm()
    sem = asyncio.Semaphore(config.MAX_CONCURRENCY)

    async def one(c):
        async with sem:
            return await bedrock.embed(c["text"])

    vecs = await asyncio.gather(*(one(c) for c in chunks))
    config.INDEX_DIR.mkdir(parents=True, exist_ok=True)
    np.save(config.INDEX_DIR / "vectors.npy", np.array(vecs, dtype="float32"))
    (config.INDEX_DIR / "chunks.json").write_text(json.dumps(chunks), encoding="utf-8")
    tokens = sum(len(c["text"]) for c in chunks) / 4
    print(f"saved index, dim={config.EMBED_DIM}, est. embedding cost ${tokens / 1e6 * config.EMBED_PRICE_PER_M:.5f}")


if __name__ == "__main__":
    asyncio.run(main())
