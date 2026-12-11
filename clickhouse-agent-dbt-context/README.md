# clickhouse-agent-dbt-context

dbt に書いたテーブルと列の説明から、データ分析エージェント（ClickHouse Agents など）に渡すコンテキストを作るサンプルです。データはすべて架空のものです。

| フォルダ | 内容 |
|---|---|
| `dbt/` | サンプルの dbt プロジェクト。raw、staging、dds、marts の 4 層 |
| `agent/glossary.yml` | 業務用語とエンティティの定義 |
| `agent/instructions.md` | エージェントの指示文 |
| `agent/context/` | 常に読ませるルール（テーブルの優先ルール、SQL の書き方） |
| `agent/skills/` | 必要なときだけ読ませるスキル |
| `agent/scripts/compile_context.py` | dbt の manifest.json からコンテキストを組み立てる |
| `agent/tests/` | スキルと説明文の決まりを検査するテスト |
| `sql/agent_role.sql` | エージェント用のロール |

## 動かし方

ClickHouse をローカルで起動しておきます（`clickhousectl local server start` など）。

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

cd dbt
DBT_PROFILES_DIR=. ../.venv/bin/dbt build
cd ..

.venv/bin/pytest agent/tests
.venv/bin/python agent/scripts/compile_context.py
```

`agent/build/` に、エージェントへ渡すファイルができます。

- `context_compiled.md`：コンテキストファイル
- `instructions.md`：指示文
- `skills/`：スキル

ClickHouse Cloud に対して動かすときは、`DBT_CH_HOST`、`DBT_CH_PORT`（8443）、`DBT_CH_USER`、`DBT_CH_PASSWORD`、`DBT_CH_SECURE`（true）を設定します。

`main` へ push すると、GitHub Actions（`.github/workflows/compile-agent-context.yml`）が同じ処理を行い、`agent/build/` を成果物として保存します。
