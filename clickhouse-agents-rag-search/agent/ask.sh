#!/bin/sh
# Stand-in for a ClickHouse Agent: Claude Code with only the semantic_search MCP tool attached.
# Usage: agent/ask.sh "<question>" <output.json>
cd "$(dirname "$0")/.."
claude -p "$1" \
  --mcp-config agent/mcp.json --strict-mcp-config \
  --allowedTools "mcp__clickhouse-rag__semantic_search" \
  --append-system-prompt "$(cat agent/instructions.md)" \
  --output-format json < /dev/null > "$2"
