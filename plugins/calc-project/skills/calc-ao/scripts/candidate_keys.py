"""Generate read-only AO lookup arguments from per-RQ progress records."""

import argparse
import json
import re
from pathlib import Path

LEVELS = (("rqs", "RQ"), ("specs", "SPEC"), ("tasks", "TASK"), ("runs", "RUN"))


def candidates(node, parent, depth=0):
    resource, prefix = LEVELS[depth]
    identifier = node["id"]
    if not re.fullmatch(rf"{prefix}-[0-9]{{3,}}", identifier):
        raise ValueError(f"invalid {prefix} ID under {parent}")
    key = f"{parent}/{identifier}"
    yield resource, key
    if depth + 1 < len(LEVELS):
        children = node[LEVELS[depth + 1][0]]
        if not isinstance(children, list):
            raise ValueError(f"invalid children under {key}")
        for child in children:
            yield from candidates(child, key, depth + 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project_id")
    parser.add_argument("trackers", type=Path, nargs="+")
    parser.add_argument("--resource", choices=dict(LEVELS))
    args = parser.parse_args()
    if not args.project_id.strip() or "/" in args.project_id:
        parser.error("expected a single project ID")
    rows = {}
    for path in args.trackers:
        try:
            tracker = json.loads(path.read_text(encoding="utf-8"))
            if tracker["schema_version"] != 1:
                raise ValueError("unsupported tracker version")
            for resource, key in candidates(tracker["rq"], args.project_id):
                if key in rows:
                    raise ValueError(f"duplicate key {key}")
                rows[key] = (resource, path)
        except (OSError, KeyError, TypeError, ValueError) as exc:
            parser.error(f"{path}: {exc}")
    for key, (resource, path) in rows.items():
        if args.resource is None or args.resource == resource:
            request = dict(project_id=args.project_id, resource=resource, key=key)
            print(json.dumps(dict(tracker=str(path), request=request), ensure_ascii=False))


if __name__ == "__main__":
    main()
