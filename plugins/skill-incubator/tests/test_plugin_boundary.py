from __future__ import annotations

import json
from pathlib import Path


PLUGIN = Path(__file__).resolve().parents[1]
ROOT = PLUGIN.parents[1]
PAPER = ROOT / "plugins" / "paper-project"


def load_json(path: Path) -> dict[str, object]:
    return json.loads(path.read_text(encoding="utf-8"))


def check_skill_incubator_owns_expected_skills() -> None:
    manifest = load_json(PLUGIN / ".codex-plugin" / "plugin.json")
    assert manifest["name"] == "skill-incubator"

    skill_names = {
        path.parent.name for path in (PLUGIN / "skills").glob("*/SKILL.md")
    }
    assert skill_names == {
        "cangjie-skill",
        "ppt-master",
        "scholar-evaluation",
    }
    for skill_name in skill_names:
        assert (PLUGIN / "skills" / skill_name / "SKILL.md").is_file()
        assert not (PAPER / "skills" / skill_name).exists()


def check_paper_project_no_longer_owns_incubator_skills() -> None:
    for skill_name in (
        "cangjie-skill",
        "paper2ppt",
        "ppt-master",
        "prl-polishing",
        "scholar-evaluation",
    ):
        assert not (PAPER / "skills" / skill_name).exists()


def check_terminology_ledger_is_owned_by_each_remaining_consumer() -> None:
    relative = Path("references/paper-writing/write-terminology-ledger.md")
    assert (PAPER / "skills" / "prl-writing" / relative).is_file()
    assert not (
        PAPER / "resources" / "paper-writing" / "write-terminology-ledger.md"
    ).exists()


def check_repository_navigation_exposes_skill_incubator() -> None:
    marketplace = load_json(ROOT / ".agents" / "plugins" / "marketplace.json")
    entries = {entry["name"]: entry for entry in marketplace["plugins"]}
    assert entries["skill-incubator"]["source"]["path"] == (
        "./plugins/skill-incubator"
    )

    agents = (ROOT / "AGENTS.md").read_text(encoding="utf-8")
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    paper_readme = (PAPER / "README.md").read_text(encoding="utf-8")
    assert "plugins/skill-incubator/" in agents
    assert "[skill-incubator](plugins/skill-incubator/)" in readme
    assert "plugins/skill-incubator/skills/paper2ppt/SKILL.md" not in readme
    assert "plugins/skill-incubator/skills/ppt-master/SKILL.md" in readme
    assert "plugins/skill-incubator/skills/prl-polishing/SKILL.md" not in readme
    assert "plugins/paper-project/skills/prl-polishing/SKILL.md" not in readme
    assert "`paper2ppt`" not in paper_readme
    assert "`ppt-master`" not in paper_readme
    assert "- `prl-polishing`" not in paper_readme
    assert "plugins/calc-project/skills/domain-research/SKILL.md" in readme
    assert not (PLUGIN / "skills/domain-research").exists()


def test_skill_incubator_boundary() -> None:
    check_skill_incubator_owns_expected_skills()
    check_paper_project_no_longer_owns_incubator_skills()
    check_terminology_ledger_is_owned_by_each_remaining_consumer()
    check_repository_navigation_exposes_skill_incubator()
