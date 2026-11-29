"""Install independent Codex skill copies from a vibe-dft release."""

import argparse
import json
import shutil
import sys
import tarfile
import tempfile
from pathlib import Path


PLUGINS = ("calc-project", "paper-project", "osm-project", "skill-incubator")
IGNORE = shutil.ignore_patterns(".git", "__pycache__", ".pytest_cache", "*.pyc",
                                "*.pyo", ".env", ".venv", "node_modules")


def install(source, agents, setup_only):
    destination = agents / "skills" / ("vibe-dft-setup" if setup_only else "vibe-dft")
    if destination.exists() or destination.is_symlink():
        if (destination / "versions.json").is_file():
            print(f"沿用已有技能 {destination}", file=sys.stderr)
            return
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
    print(destination, file=sys.stderr)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, type=Path, help="release archive or unpacked source directory")
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--user-setup", action="store_true")
    scope.add_argument("--project", type=Path)
    args = parser.parse_args()
    base = Path.home() if args.user_setup else args.project
    install(args.source.resolve(), base.resolve() / ".agents", args.user_setup)
