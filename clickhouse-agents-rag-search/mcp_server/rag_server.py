"""MCP server that exposes vector search over a ClickHouse table as one tool.

The agent passes plain text. This server embeds it with the same model that embedded
the documents, runs the nearest-neighbour query in ClickHouse, and returns the passages.
The vector never passes through the model's context.

  uv run --with "mcp[cli]" --with httpx python mcp_server/rag_server.py

Transport: Streamable HTTP on http://localhost:8765/mcp (what ClickHouse Agents speaks).
"""
import os

import httpx
from mcp.server.mcpserver import MCPServer

CH_URL = os.environ.get("CH_URL", "http://localhost:18125/")
CH_USER = os.environ.get("CH_USER", "rag_reader")
CH_PASSWORD = os.environ.get("CH_PASSWORD", "rag_reader")
EMBED_URL = os.environ.get("EMBED_URL", "http://localhost:8089/v1/embeddings")
EMBED_MODEL = os.environ.get("EMBED_MODEL", "paraphrase-multilingual-mpnet-base-v2")
EMBED_API_KEY = os.environ.get("EMBED_API_KEY", "")

mcp = MCPServer("clickhouse-rag")

SEARCH_SQL = """
SELECT passage_id, title, text,
       round(cosineDistance(embedding, {v:Array(Float32)}), 4) AS distance
FROM passages
ORDER BY distance
LIMIT {k:UInt32}
FORMAT JSON
"""


def embed(text: str) -> list[float]:
    headers = {"Authorization": f"Bearer {EMBED_API_KEY}"} if EMBED_API_KEY else {}
    r = httpx.post(EMBED_URL, json={"input": text, "model": EMBED_MODEL}, headers=headers, timeout=60)
    r.raise_for_status()
    return r.json()["data"][0]["embedding"]


@mcp.tool()
def semantic_search(query: str, top_k: int = 5) -> list[dict]:
    """Search the knowledge base (Japanese Wikipedia passages stored in ClickHouse) by meaning.

    Use this when the user asks a question in natural language and the answer is expected
    to be found in document text, even if the wording differs from the documents.
    Returns the closest passages with their id, title, text, and cosine distance
    (smaller is closer). Cite passage_id and title when answering.

    Args:
        query: The question or search text, in the user's own words.
        top_k: Number of passages to return (1-20).
    """
    top_k = max(1, min(int(top_k), 20))
    vector = embed(query)
    # Parameters travel as multipart form fields: a 768-float literal is too long for a URL.
    r = httpx.post(
        CH_URL,
        params={"query": SEARCH_SQL, "readonly": 1},
        files={"param_v": (None, "[" + ",".join(map(str, vector)) + "]"), "param_k": (None, str(top_k))},
        auth=(CH_USER, CH_PASSWORD),
        timeout=60,
    )
    if r.status_code != 200:
        raise RuntimeError(f"ClickHouse error: {r.text[:500]}")
    return r.json()["data"]


if __name__ == "__main__":
    # Listens on localhost only. Put a TLS-terminating proxy that checks the bearer token in front.
    mcp.run(transport="streamable-http", host="127.0.0.1", port=int(os.environ.get("PORT", "8765")))
