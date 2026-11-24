"""Freeze the current plugin working files in a versioned installation archive."""

import argparse
import io
import json
import os
import re
import subprocess
import tarfile
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def build(version):
    if not re.fullmatch(r"[0-9]+(?:\.[0-9]+)+", version):
        raise SystemExit("Use a numeric release version, for example 2.1")
    output = ROOT / "releases" / f"vibe-dft-{version}.tar.gz"
    output.parent.mkdir(exist_ok=True)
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
            for relative in sorted(set(os.fsdecode(paths).split("\0")) - {""}):
                path = ROOT / relative
                if path.is_symlink():
                    raise ValueError(f"Release requires self-contained files: {relative}")
                if path.is_file():
                    bundle.add(path, arcname=relative, recursive=False)
        os.link(archive, output)
    print(output)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    build(parser.parse_args().version)
