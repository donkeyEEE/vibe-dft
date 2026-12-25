"""Freeze the current plugin working files in a versioned installation archive."""

import argparse
import hashlib
import io
import json
import os
import re
import subprocess
import tarfile
import tempfile
import zipfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def build(version):
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)+", version):
        raise SystemExit("Use a numeric release version, for example 2.1")
    output = ROOT / "releases" / f"vibe-dft-{version}.tar.gz"
    output.parent.mkdir(exist_ok=True)
    entry = output.with_name(f"vibe-dft-entry-{version}.zip")
    if entry.exists():
        raise SystemExit(f"Release already exists: {entry}")
    if output.exists():
        raise SystemExit(f"Release already exists: {output}")
    paths = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", "plugins"],
        cwd=ROOT,
    )
    with tempfile.TemporaryDirectory(dir=output.parent) as tempdir:
        archive = Path(tempdir) / output.name
        with tarfile.open(archive, "w:gz", compresslevel=6) as bundle:
            data = (json.dumps({"version": version}) + "\n").encode()
            header = tarfile.TarInfo("release.json")
            header.size = len(data)
            bundle.addfile(header, io.BytesIO(data))
            files = sorted(set(os.fsdecode(paths).split("\0")) - {""})
            skills = [Path(f) for f in files if Path(f).match("plugins/*/skills/*/SKILL.md")
                      and (ROOT / f).is_file()]
            packages = sorted({path.parts[1] for path in skills})
            manifest = {"entries": [{"path": f".agents/skills/vibe-dft/{p}/skills"} for p in packages]}
            data = (json.dumps(manifest, indent=2) + "\n").encode()
            header = tarfile.TarInfo("skills.json")
            header.size = len(data)
            bundle.addfile(header, io.BytesIO(data))
            for relative in files:
                path = ROOT / relative
                if path.is_symlink():
                    raise ValueError(f"Release requires self-contained files: {relative}")
                if path.is_file():
                    bundle.add(path, arcname=relative, recursive=False)
        with archive.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        templates = ROOT / "tools/skill_entry"
        with zipfile.ZipFile(Path(tempdir) / entry.name, "w", zipfile.ZIP_DEFLATED) as z:
            for name in ("SKILL.md", "install.py"):
                text = (templates / (name + ".in")).read_text()
                text = text.replace("@VERSION@", version).replace("@SHA256@", digest)
                z.writestr("vibe-dft/" + name, text.replace("@COUNT@", str(len(skills))))
        os.link(archive, output)
        os.link(Path(tempdir) / entry.name, entry)
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    build(parser.parse_args().version)
