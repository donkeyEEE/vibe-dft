"""Run the installed project copy with its explicitly chosen or managed Python."""
import argparse
import hashlib
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from ao_lite.runtime import HOME, startup_lock
from ao_lite.cli import parser as cli_parser

HERE = Path(__file__).resolve().parent
REQUIREMENTS = HERE.parent / "requirements.txt"
PROBE = """import sqlite3, sys, fastapi, uvicorn, yaml
from importlib.metadata import version
if sys.version_info < (3, 11): sys.exit("AO Lite requires Python 3.11+")
for spec in sys.argv[1:]:
    name, expected = spec.split('==')
    if version(name) != expected: sys.exit('Expected '+spec+', found '+version(name))
"""


def verify(python, requirements):
    result = subprocess.run([python, "-I", "-X", "utf8", "-c", PROBE, *requirements],
                            capture_output=True, encoding="utf-8")
    if result.returncode:
        raise ValueError(f"AO Lite Python {python}: {result.stderr.strip()}")
    return python


def provision(explicit=None):
    requirements = REQUIREMENTS.read_text(encoding="utf-8").splitlines()
    key = hashlib.sha256(REQUIREMENTS.read_bytes()).hexdigest()[:16]
    pointer = HOME / f"python-{key}.txt"
    with startup_lock():
        if explicit:
            # Never install into a user-selected interpreter.
            python = verify(Path(explicit).absolute(), requirements)
        elif pointer.exists():
            python = Path(pointer.read_text(encoding="utf-8").strip())
            if python.is_file():
                return verify(python, requirements)
        if not explicit:
            # Create at its final path: venv entry points embed absolute paths.
            prefix = Path(tempfile.mkdtemp(prefix=f"env-{key}-", dir=HOME))
            try:
                conda = shutil.which("conda")
                if conda:
                    subprocess.run([conda, "create", "--yes", "--prefix", prefix, "python=3.11", "pip"],
                                   stdout=sys.stderr, check=True)
                    python = prefix / ("python.exe" if os.name == "nt" else "bin/python")
                else:
                    subprocess.run([sys.executable, "-m", "venv", prefix], check=True)
                    python = prefix / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
                subprocess.run([python, "-I", "-m", "pip", "install", "--disable-pip-version-check",
                                "-r", REQUIREMENTS], stdout=sys.stderr, check=True)
                verify(python, requirements)
            except BaseException:
                shutil.rmtree(prefix, ignore_errors=True)
                raise
        with tempfile.NamedTemporaryFile(mode="w", encoding="utf-8", dir=HOME, delete=False) as out:
            out.write(str(python))
        os.replace(out.name, pointer)
        return python


def main():
    parser = argparse.ArgumentParser(description=__doc__, add_help=False, allow_abbrev=False)
    parser.add_argument("--python", default=os.environ.get("AO_LITE_PYTHON"))
    args, commands = parser.parse_known_args()
    if not commands or commands == ["--help"]:
        print("launch.py [--python PATH] --project ROOT start|open|stop|status|snapshot|sync|rebuild|add\n"
              "launch.py [--python PATH] ontology --project ROOT export|import FILE [--replace]")
        return 0
    if commands[0] == "ontology":
        python = provision(args.python)
        return subprocess.call([python, "-E", "-s", "-X", "utf8", HERE / "model.py", *commands[1:]])
    command = cli_parser().parse_args(commands).command
    # Status and stop can talk to the running service with the standard library.
    python = sys.executable if command in ("status", "stop") else provision(args.python)
    return subprocess.call([python, "-E", "-s", "-X", "utf8", HERE / "ao.py", *commands])


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"AO Lite: {error}")
