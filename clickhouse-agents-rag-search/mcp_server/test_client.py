"""Connect to the RAG MCP server over Streamable HTTP, list its tools, and call semantic_search.

  uv run --with "mcp[cli]" python mcp_server/test_client.py
"""
import asyncio, json, time
from mcp import Client

URL = "http://127.0.0.1:8765/mcp"
QUESTIONS = ["お茶の産地として有名な狭山は何県にある？", "島崎藤村が書いた、木曽路で始まる小説"]


async def main():
    async with Client(URL) as client:
        print("server:", client.server_info.name, "| protocol:", client.protocol_version)
        tools = await client.list_tools()
        for t in tools.tools:
            print("tool:", t.name, "| params:", list(t.input_schema["properties"]))
            print("  description:", t.description.splitlines()[0])
        for q in QUESTIONS:
            t0 = time.time()
            res = await client.call_tool("semantic_search", {"query": q, "top_k": 3})
            print(f"== {q}  ({time.time()-t0:.2f}s, is_error={res.is_error})")
            rows = (res.structured_content or {}).get("result") or [json.loads(c.text) for c in res.content]
            for r in rows:
                print("  ", r["passage_id"], r["title"], r["distance"], r["text"][:40])


asyncio.run(main())
