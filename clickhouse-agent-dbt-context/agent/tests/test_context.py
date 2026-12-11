"""コンテキストとスキルの決まりを検査する。LLM は呼ばない。"""
import json
import re
from pathlib import Path

import pytest
import yaml

AGENT = Path(__file__).resolve().parent.parent
MANIFEST = AGENT.parent / "dbt" / "target" / "manifest.json"
CATALOG_LIMIT = 250  # スキル一覧の 1 行（- name: description）が切られる長さ


def skills() -> dict:
    found = {}
    for path in sorted((AGENT / "skills").glob("*/SKILL.md")):
        front = yaml.safe_load(path.read_text().split("---")[1])
        found[front["name"]] = (path, front)
    return found


def exposed_models() -> list:
    manifest = json.loads(MANIFEST.read_text())
    return [
        n for n in manifest["nodes"].values()
        if n["resource_type"] == "model" and n["meta"].get("agent_access") and not n["meta"].get("legacy")
    ]


def terms() -> dict:
    return yaml.safe_load((AGENT / "glossary.yml").read_text())


@pytest.mark.parametrize("name", skills())
def test_skill_folder_matches_name(name):
    path, _ = skills()[name]
    assert path.parent.name == name


@pytest.mark.parametrize("name", skills())
def test_skill_catalog_entry_fits(name):
    _, front = skills()[name]
    entry = f"- {name}: {' '.join(front['description'].split())}"
    assert len(entry) <= CATALOG_LIMIT, f"{len(entry)} 文字。{CATALOG_LIMIT} 文字で切られる"


@pytest.mark.parametrize("name", skills())
def test_skill_reference_files_exist(name):
    path, _ = skills()[name]
    for ref in re.findall(r"skills/[\w\-/.]+", path.read_text()):
        assert (AGENT / ref).is_file(), f"{ref} がありません"


def test_glossary_skills_exist():
    t = terms()
    for item in t["glossary"] + t["entities"]:
        if item.get("skill"):
            assert item["skill"] in skills(), f"{item['name']} のスキル {item['skill']} がありません"


@pytest.mark.parametrize("model", exposed_models(), ids=lambda m: m["name"])
def test_exposed_model_is_documented(model):
    assert model["description"].strip(), "テーブルの説明がありません"
    assert model["meta"].get("granularity"), "meta.granularity（1 行が何か）がありません"
    missing = [c for c, spec in model["columns"].items() if not spec["description"].strip()]
    assert not missing, f"説明の無い列: {missing}"


@pytest.mark.parametrize("model", exposed_models(), ids=lambda m: m["name"])
def test_exposed_model_tags_are_defined(model):
    t = terms()
    known = {x["name"] for x in t["glossary"]} | {x["name"] for x in t["entities"]}
    tags = model["meta"].get("glossary", []) + [model["meta"].get("entity")]
    unknown = [x for x in tags if x and x not in known]
    assert not unknown, f"glossary.yml に無い用語: {unknown}"
