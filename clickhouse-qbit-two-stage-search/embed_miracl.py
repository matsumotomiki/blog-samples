"""Embed MIRACL-ja passages with a ruri-v3 model and write Parquet shards.

Each shard holds docid, title, text and the embedding (list<float32>).
Shards that already exist are skipped, so the job can be stopped and resumed.

Usage:
  python -I embed_miracl.py --out OUT_DIR --model cl-nagoya/ruri-v3-310m \
      [--docids keep.txt] [--limit N] [--shard-size 20000] docs-0.jsonl.gz [docs-1.jsonl.gz ...]
"""
import argparse
import gzip
import json
import os
import time

import pyarrow as pa
import pyarrow.parquet as pq
import torch
from sentence_transformers import SentenceTransformer

DOC_PREFIX = "検索文書: "

ap = argparse.ArgumentParser()
ap.add_argument("inputs", nargs="+")
ap.add_argument("--out", required=True)
ap.add_argument("--model", default="cl-nagoya/ruri-v3-310m")
ap.add_argument("--docids", help="file with one docid per line; only these are embedded")
ap.add_argument("--limit", type=int, default=0, help="stop after this many passages (0 = all)")
ap.add_argument("--shard-size", type=int, default=20000)
ap.add_argument("--batch-size", type=int, default=32)
ap.add_argument("--max-seq", type=int, default=512)
args = ap.parse_args()

keep = None
if args.docids:
    with open(args.docids, encoding="utf-8") as f:
        keep = {line.strip() for line in f if line.strip()}

os.makedirs(args.out, exist_ok=True)
device = "mps" if torch.backends.mps.is_available() else "cpu"
model = SentenceTransformer(args.model, device=device)
model.max_seq_length = args.max_seq
dim = model.get_sentence_embedding_dimension()
print(f"model={args.model} device={device} dim={dim}", flush=True)

schema = pa.schema(
    [("docid", pa.string()), ("title", pa.string()), ("text", pa.string()), ("emb", pa.list_(pa.float32()))]
)


def passages():
    n = 0
    for path in args.inputs:
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line in f:
                d = json.loads(line)
                if keep is not None and d["docid"] not in keep:
                    continue
                yield d
                n += 1
                if args.limit and n >= args.limit:
                    return


def write_shard(idx, rows):
    path = os.path.join(args.out, f"part-{idx:05d}.parquet")
    if os.path.exists(path):
        return 0.0
    t0 = time.time()
    texts = [DOC_PREFIX + r["title"] + "\n" + r["text"] for r in rows]
    emb = model.encode(texts, batch_size=args.batch_size, normalize_embeddings=True, show_progress_bar=False)
    table = pa.table(
        {
            "docid": [r["docid"] for r in rows],
            "title": [r["title"] for r in rows],
            "text": [r["text"] for r in rows],
            "emb": pa.FixedSizeListArray.from_arrays(pa.array(emb.astype("float32").ravel()), dim).cast(
                pa.list_(pa.float32())
            ),
        },
        schema=schema,
    )
    tmp = path + ".tmp"
    pq.write_table(table, tmp, compression="zstd")
    os.replace(tmp, path)
    return time.time() - t0


total, started = 0, time.time()
shard, idx = [], 0
for d in passages():
    shard.append(d)
    if len(shard) >= args.shard_size:
        dt = write_shard(idx, shard)
        total += len(shard)
        rate = f"{len(shard)/dt:.0f} docs/s" if dt else "skipped"
        print(f"shard {idx} done, total={total} ({rate}, elapsed {(time.time()-started)/60:.1f} min)", flush=True)
        shard, idx = [], idx + 1
if shard:
    write_shard(idx, shard)
    total += len(shard)
with open(os.path.join(args.out, "DONE"), "w") as f:
    f.write(f"{total}\n")
print(f"finished: {total} passages, {(time.time()-started)/60:.1f} min", flush=True)
