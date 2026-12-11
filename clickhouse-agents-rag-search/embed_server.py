"""Minimal OpenAI-compatible embeddings server running natively on the host.

ClickHouse's aiEmbed() talks to any OpenAI-compatible /v1/embeddings endpoint, so this
stands in for a hosted provider during local tests (swap the named collection for OpenAI
in production).

  uv run --with fastembed python embed_server.py
"""
import json
import os
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from fastembed import TextEmbedding

MODEL = os.environ.get("EMBED_MODEL", "sentence-transformers/paraphrase-multilingual-mpnet-base-v2")
PORT = int(os.environ.get("PORT", "8089"))

model = TextEmbedding(MODEL)
lock = threading.Lock()  # one inference at a time; ONNX already uses every core


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        texts = body["input"] if isinstance(body["input"], list) else [body["input"]]
        with lock:
            vectors = [v.tolist() for v in model.embed(texts, batch_size=32)]
        tokens = sum(len(t) for t in texts)
        payload = json.dumps({
            "object": "list",
            "model": body.get("model", MODEL),
            "data": [{"object": "embedding", "index": i, "embedding": v} for i, v in enumerate(vectors)],
            "usage": {"prompt_tokens": tokens, "total_tokens": tokens},
        }).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)


if __name__ == "__main__":
    print(f"serving {MODEL} on :{PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
