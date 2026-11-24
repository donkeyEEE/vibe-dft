from pathlib import Path


PLUGIN = Path(__file__).resolve().parents[2]
SKILLS = PLUGIN / "skills"
GET_ZOTERO = SKILLS / "get-zotero"


def test_get_zotero_owns_only_acquisition_resources() -> None:
    expected = {
        "scripts/zotero.py",
        "scripts/runtime_config.py",
        "scripts/attachment_paths.py",
        "references/configuration.md",
        "references/local-api-routes.md",
        "references/troubleshooting.md",
        "references/pdf-evidence-strategy.md",
    }
    for relative in expected:
        assert (GET_ZOTERO / relative).is_file(), relative
    assert not (GET_ZOTERO / "scripts/project_storage.py").exists()
    assert not (GET_ZOTERO / "references/论文精读模板.md").exists()


def test_get_zotero_documents_the_versioned_artifact_contract() -> None:
    text = (GET_ZOTERO / "SKILL.md").read_text()
    assert "schema_version" in text
    assert "--mode {metadata-only,auto,indexed-text,pdf}" in text
    assert "用户明确要求写入 Zotero 笔记时使用本 skill" in text
    for kind in ("text-file", "pdf-file", "metadata-only", "error"):
        assert kind in text
