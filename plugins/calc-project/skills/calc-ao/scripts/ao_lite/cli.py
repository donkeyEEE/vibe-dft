"""CLI for local AO Lite. Only the service reads and writes the project database."""
import argparse
import http.client
import json
import sys
from pathlib import Path

from . import runtime


def parser():
    cli = argparse.ArgumentParser(description="AO Lite")
    cli.add_argument("--project", type=Path, required=True)
    commands = cli.add_subparsers(dest="command", required=True)
    for command in ("start", "status", "stop", "open"):
        commands.add_parser(command)
    add = commands.add_parser("add")
    add.add_argument("target", type=Path)
    add.add_argument("--name")
    sync = commands.add_parser("sync")
    for action in (sync, commands.add_parser("snapshot"), commands.add_parser("rebuild")):
        action.add_argument("--target", help="AGENTS.md 中的项目名称")
    sync.add_argument("--update", action="append", default=[])
    sync.add_argument("--delete", action="append", default=[])
    return cli


def run(args):
    state = runtime.connect(args.command)
    if state is None:
        return {"running": False}
    caller = {"root": str(args.project.resolve())}
    if args.command in ("start", "status", "open"):
        return runtime.request(state, "start", {**caller, "initialize": args.command != "status"})
    if args.command == "add":
        caller.update(target=str(args.target.resolve()), name=args.name)
    if args.command in ("snapshot", "sync", "rebuild"):
        caller.update(target=args.target)
    if args.command == "sync":
        caller.update(updates=args.update, deletes=args.delete)
    return runtime.request(state, args.command, caller)


def main():
    if sys.argv[1:] == ["--serve"]:
        from .service import serve

        serve(sys.stdin.read(), runtime.STATE)
        return 0
    args = parser().parse_args()
    try:
        result = run(args)
    except (OSError, ValueError, KeyError, http.client.HTTPException) as exc:
        print(f"AO Lite {args.project} {args.command} {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=False))
    return 0
