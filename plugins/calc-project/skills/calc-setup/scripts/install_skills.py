"""Install independent Codex and Antigravity skill copies from a vibe-dft release."""

import argparse
import contextlib
import hashlib
import tomllib
import json
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path


PLUGINS = ("calc-project", "paper-project", "osm-project", "skill-incubator")
IGNORE = shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", "*.pyc",
                                "*.pyo", ".env", ".venv", "node_modules")


def register_skills(manifest, paths):
    """Append missing directories, retaining user filters and other manifest fields."""
    if manifest.is_symlink():
        raise ValueError(f"Cannot replace linked manifest: {manifest}")
    data = json.loads(manifest.read_text()) if manifest.exists() else {}
    if not isinstance(data, dict) or not isinstance(data.get("entries", []), list):
        raise ValueError(f"Invalid skills manifest: {manifest}")
    entries = data.setdefault("entries", [])
    known = {str(Path(item["path"])) for item in entries
             if isinstance(item, dict) and isinstance(item.get("path"), str)}
    additions = [{"path": str(path)} for path in paths if str(path) not in known]
    if not additions:
        return
    entries.extend(additions)
    manifest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=manifest.parent) as tmp:
        output = Path(tmp) / manifest.name
        output.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n")
        if manifest.exists():
            shutil.copymode(manifest, output)
        output.replace(manifest)


def register_bundle(agents, setup_only, template=None):
    if setup_only:
        register_skills(agents.parent / ".gemini/config/skills.json",
                        ["~/.agents/skills/vibe-dft-setup/calc-project/skills"])
        return
    root = agents / "skills/vibe-dft"
    paths = sorted(path.relative_to(agents.parent) for path in root.glob("*/skills") if path.is_dir())
    if template and template.is_file():
        expected = [Path(item["path"]) for item in json.loads(template.read_text())["entries"]]
        if sorted(expected) != paths:
            raise ValueError("Release skills.json does not match the installed plugins")
        paths = expected
    register_skills(agents / "skills.json", paths)


def _agent_digest(folder):
    """Fingerprint the full owned tree, so extra or changed notes prevent replacement."""
    digest = hashlib.sha256()
    cards = folder / "anderson"
    if not cards.is_dir() or cards.is_symlink():
        return None
    for path in [folder / "anderson.toml", *sorted(cards.rglob("*"))]:
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            return None
        if path.is_dir() and path != folder / "anderson.toml":
            continue
        if not path.is_file():
            return None
        digest.update(path.relative_to(folder).as_posix().encode() + b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def deploy_anderson(plugins, project, *, apply=False):
    """Preview, install or update the project role without adopting user-owned copies."""
    source = plugins / "paper-project/agents"
    if not (source / "anderson.toml").is_file():
        return None  # older release
    target = project / ".codex/agents"
    config, notes, marker = "anderson.toml", "anderson", ".vibe-dft-anderson.sha256"
    paths = (notes, config, marker)
    result = {"path": str(target / config), "action": "conflict"}
    incoming = _agent_digest(source)
    if not incoming or not any((source / notes).rglob("*.md")):
        raise ValueError(f"Incomplete Anderson package: {source}")
    for path in (target.parent, target, *(target / name for name in paths)):
        if path.is_symlink() or getattr(path, "is_junction", lambda: False)():
            return result
    for other in target.glob("*.toml"):
        if other.name == config or other.is_symlink() or not other.is_file():
            continue
        try:
            if tomllib.loads(other.read_text(encoding="utf-8")).get("name") == "anderson":
                return {**result, "path": str(other)}
        except (ValueError, OSError):
            continue
    present = [name for name in paths if (target / name).exists()]
    if present:
        current = _agent_digest(target)
        if current == incoming:
            return {**result, "action": "reuse"}
        receipt = target / marker
        if not current or not receipt.is_file() or receipt.read_bytes() != current.encode():
            return result
    result["action"] = "update" if present else "install"
    if not apply:
        return result
    target.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        stage = Path(tmp)
        shutil.copytree(source / notes, stage / notes)
        shutil.copy2(source / config, stage / config)
        (stage / marker).write_bytes(incoming.encode())
        with contextlib.ExitStack() as rollback:
            for name in present:
                backup = stage / ("old-" + name)
                (target / name).rename(backup)
                rollback.callback(backup.rename, target / name)
            for name in paths:
                (stage / name).rename(target / name)
                rollback.callback((target / name).rename, stage / name)
            rollback.pop_all()
    return result


def install_project_agent(plugins, project):
    result = deploy_anderson(plugins, project, apply=True)
    if result:
        print(f"Anderson {result['action']} {result['path']}", file=sys.stderr)
    return result


def install(source, agents, setup_only, *, register=True):
    destination = agents / "skills" / ("vibe-dft-setup" if setup_only else "vibe-dft")
    if destination.exists() or destination.is_symlink():
        if (destination / "versions.json").is_file():
            if register:
                register_bundle(agents, setup_only)
            print(f"沿用已有技能 {destination}", file=sys.stderr)
            return None if setup_only else install_project_agent(destination, agents.parent)
        raise SystemExit(f"目标已存在，请检查 {destination}")
    agents.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=agents) as temporary:
        stage = Path(temporary) / "bundle"
        if source.is_file():
            unpacked = Path(temporary) / "source"
            with tarfile.open(source, "r:gz") as archive:
                for member in archive:
                    if not (member.isfile() or member.isdir()):
                        raise ValueError(f"Unsupported release member: {member.name}")
                    archive.extract(member, unpacked, filter="data")
            source = unpacked
            if not (source / "release.json").is_file():
                raise ValueError("Release archive missing release.json")
        versions = {}
        release = source / "release.json"
        if release.is_file():
            versions["release"] = json.loads(release.read_text())["version"]
        packages = ("calc-project",) if setup_only else PLUGINS
        # Earlier pinned releases contain only the original four plugins.
        if not setup_only and (source / "plugins/dev-engineering").exists():
            packages = (*packages, "dev-engineering")
        for package in packages:
            root = source / "plugins" / package
            manifest = root / ".codex-plugin/plugin.json"
            metadata = json.loads(manifest.read_text())
            versions[package] = metadata["version"]
            output = stage / package
            (output / ".codex-plugin").mkdir(parents=True)
            shutil.copy2(manifest, output / ".codex-plugin/plugin.json")
            if package == "paper-project" and (root / "agents/anderson.toml").is_file():
                shutil.copytree(root / "agents", output / "agents", ignore=IGNORE)
            if (root / "resources").is_dir():
                shutil.copytree(root / "resources", output / "resources", ignore=IGNORE)
            if package == "dev-engineering":
                shutil.copy2(root / "LICENSE", output / "LICENSE")
                (output / "skills").mkdir()
                shutil.copy2(root / "skills/README.md", output / "skills/README.md")
            entries = sorted((root / "skills").glob("*/SKILL.md"))
            if not entries or (package == "calc-project" and not
                               (root / "skills/calc-setup/SKILL.md").is_file()):
                raise SystemExit(f"发行目录缺少技能：{root}")
            for entry in entries:
                name = entry.parent.name
                if setup_only and name != "calc-setup":
                    continue
                target = output / "skills" / name
                shutil.copytree(entry.parent, target, ignore=IGNORE)
                if name == "calc-setup" and not setup_only:
                    # calc-rsi calls this sibling's library CLI and uses its seed data.
                    (target / "SKILL.md").unlink()
        (stage / "versions.json").write_text(json.dumps(versions, indent=2) + "\n")
        destination.parent.mkdir(exist_ok=True)
        stage.rename(destination)
        if register:
            try:
                register_bundle(agents, setup_only, source / "skills.json")
            except Exception:
                destination.rename(stage)
                raise
    print(destination, file=sys.stderr)
    return None if setup_only else install_project_agent(destination, agents.parent)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path, help="release archive or unpacked source directory")
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--user-setup", action="store_true")
    scope.add_argument("--project", type=Path)
    args = parser.parse_args()
    base = Path.home() if args.user_setup else args.project
    install(args.source.resolve(), base.resolve() / ".agents", args.user_setup)
