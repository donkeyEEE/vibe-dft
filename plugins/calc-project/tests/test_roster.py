import yaml


EXPECTED = {
    "ask-lyz",
    "calc-setup",
    "calc-rsi",
    "calc-ao",
    "calc-rq",
    "domain-research",
    "calc-to-spec",
    "calc-execute",
    "calc-ssh",
    "calc-issue",
    "calc-report",
    "calc-review",
    "show-cot",
}


def test_roster_and_invocation_policy(plugin_root):
    # Exact roster.
    assert {
        path.name for path in (plugin_root / "skills").iterdir() if path.is_dir()
    } == EXPECTED
    assert {
        path.parent.name for path in (plugin_root / "skills").glob("*/SKILL.md")
    } == EXPECTED

    # Model invoked metadata.
    for name in sorted(EXPECTED - {"ask-lyz", "show-cot"}):
        metadata = plugin_root / "skills" / name / "agents" / "openai.yaml"
        data = yaml.safe_load(metadata.read_text(encoding="utf-8"))

        assert "policy" not in data
        assert f"${name}" in data["interface"]["default_prompt"]
        assert data["interface"]["display_name"]
        assert data["interface"]["short_description"]

    # User invoked entries are explicit only.
    for name in ("ask-lyz", "show-cot"):
        metadata = plugin_root / "skills" / name / "agents" / "openai.yaml"
        data = yaml.safe_load(metadata.read_text(encoding="utf-8"))

        assert data["policy"]["allow_implicit_invocation"] is False
        assert f"${name}" in data["interface"]["default_prompt"]


def test_ask_lyz_explains_design_without_querying_progress(plugin_root):
    skill = plugin_root / "skills/ask-lyz"
    router = (skill / "SKILL.md").read_text(encoding="utf-8")
    interface = yaml.safe_load((skill / "agents/openai.yaml").read_text(encoding="utf-8"))["interface"]
    for heading in ("插件组织", "设计理念", "选择入口", "安装与版本"):
        assert f"## {heading}" in router
    for component in ("calc-project", "paper-project", "osm-project", "dev-engineering", "skill-incubator"):
        assert component in router
    for name in EXPECTED - {"ask-lyz"}:
        assert f"`${name}`" in router
    assert "不读取项目进度记录" in router
    assert "调用 `$show-cot`" not in router
    assert "## 进度查询" not in router
    assert "进度" not in str(interface)
    assert "[领域术语](../../resources/project-context.md)" in router
    assert "[字段契约](../../resources/progress-tracker.md)" in router
    for detail in (".agents/skills/vibe-dft/versions.json", "~/.agents/skills/vibe-dft-setup/versions.json", "--source"):
        assert detail in router
