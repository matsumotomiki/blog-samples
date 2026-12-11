# clickhouse-agents-rag-search

エージェントに ClickHouse のデータを RAG 検索させる 3 つの方法（SQL だけで検索、MCP サーバーを自作、全文検索）を、ローカルで試したときのコードです。

| ファイル | 内容 |
|---|---|
| `docker-compose.yml`, `users.d/` | ClickHouse と AI 関数の設定 |
| `embed_server.py` | ローカルで動かす OpenAI 互換の埋め込みサーバー |
| `sql/` | セットアップ、JQaRA の投入、読み取り専用ユーザー、全文検索、検索、評価 |
| `mcp_server/rag_server.py` | ベクトル検索を 1 つのツールとして公開する MCP サーバー |
| `mcp_server/test_client.py` | MCP サーバーへ接続してツールを呼ぶ確認用クライアント |
| `skills/semantic-search/SKILL.md` | SQL だけで検索する書き方をエージェントに渡すスキル |
| `agent/` | Claude Code をエージェント役にして質問するスクリプトと指示文 |
