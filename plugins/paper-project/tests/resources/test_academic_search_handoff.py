from pathlib import Path

import yaml


def test_academic_search_design_handoff():
    skill = Path(__file__).resolve().parents[2] / "skills/nature-academic-search"
    body = (skill / "SKILL.md").read_text()
    assert "$calc-project:calc-to-spec" in body
    assert ".research/outputs/" in body
    assert (skill / "references/zotero-sources.md").is_file()
    workflows = yaml.safe_load((skill / "manifest.yaml").read_text())["axes"]["workflow"]["values"]
    for path in workflows.values():
        assert (skill / path).is_file()
