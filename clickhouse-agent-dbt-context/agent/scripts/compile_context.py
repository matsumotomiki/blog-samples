"""dbt の manifest.json から、エージェントに渡すコンテキストを組み立てる。

出力（agent/build/ 以下）:
  context_compiled.md  常に読ませるコンテキスト。列の定義は入れない
  instructions.md      エージェントの指示文
  skills/              {{ ref() }} を実際のテーブル名に置き換えたスキル
"""
import argparse
import json
import re
import sys
from pathlib import Path

import yaml

AGENT = Path(__file__).resolve().parent.parent
REF = re.compile(r"\{\{\s*ref\('([^']+)'\)\s*\}\}")


def load_models(manifest_path: Path) -> dict:
    manifest = json.loads(manifest_path.read_text())
    return {
        node["name"]: node
        for node in manifest["nodes"].values()
        if node["resource_type"] in ("model", "seed")
    }


def render(text: str, models: dict) -> str:
    def repl(match):
        name = match.group(1)
        if name not in models:
            sys.exit(f"ref('{name}') が dbt のモデルにありません")
        node = models[name]
        return f"{node['schema']}.{node['alias'] or node['name']}"

    return REF.sub(repl, text)


def as_list(value) -> list:
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--manifest", default=str(AGENT.parent / "dbt" / "target" / "manifest.json"))
    args = parser.parse_args()

    models = load_models(Path(args.manifest))
    terms = yaml.safe_load((AGENT / "glossary.yml").read_text())
    skill_of = {t["name"]: t["skill"] for t in terms["glossary"] + terms["entities"] if t.get("skill")}

    def marked(name: str) -> str:
        return f"{name}（先にスキル {skill_of[name]} を読むこと）" if name in skill_of else name

    exposed = sorted(
        (m for m in models.values() if m["meta"].get("agent_access") and not m["meta"].get("legacy")),
        key=lambda m: (m["schema"], m["name"]),
    )

    out = []
    for chunk in sorted((AGENT / "context").glob("[0-9]*.md")):
        out.append(render(chunk.read_text().strip(), models))

    out.append("### 用語集\n\n" + "\n".join(
        f"- **{marked(t['name'])}**: {t['description']}" for t in terms["glossary"]))

    used = {e for m in exposed for e in as_list(m["meta"].get("entity"))}
    out.append("### エンティティ\n\n" + "\n".join(
        f"- **{marked(e['name'])}**: {e['description']}" for e in terms["entities"] if e["name"] in used))

    entries = []
    for m in exposed:
        meta = m["meta"]
        lines = [f"#### {m['name']}", f"- Schema: {m['schema']}"]
        if meta.get("type"):
            lines.append(f"- 種類: {meta['type']}")
        if meta.get("granularity"):
            lines.append(f"- 粒度: {meta['granularity']}")
        if meta.get("entity"):
            lines.append("- Entity: " + "、".join(marked(e) for e in as_list(meta["entity"])))
        if meta.get("glossary"):
            lines.append("- Glossary: " + "、".join(marked(g) for g in as_list(meta["glossary"])))
        lines.append("")
        lines.append(" ".join(m["description"].split()))
        entries.append("\n".join(lines))
    out.append("### データ辞書\n\n列は載せていない。指示文の「列の調べ方」で調べること。\n\n" + "\n\n".join(entries))

    build = AGENT / "build"
    build.mkdir(exist_ok=True)
    compiled = "\n\n".join(out) + "\n"
    (build / "context_compiled.md").write_text(compiled)
    (build / "instructions.md").write_text(render((AGENT / "instructions.md").read_text(), models))
    for src in (AGENT / "skills").rglob("*"):
        if src.is_file():
            dst = build / "skills" / src.relative_to(AGENT / "skills")
            dst.parent.mkdir(parents=True, exist_ok=True)
            dst.write_text(render(src.read_text(), models))

    skipped = [m["name"] for m in models.values() if m["meta"].get("legacy")]
    print(f"データ辞書に載せたテーブル: {len(exposed)}（legacy で除外: {', '.join(skipped) or 'なし'}）")
    print(f"context_compiled.md: {len(compiled.encode())} バイト")


if __name__ == "__main__":
    main()
