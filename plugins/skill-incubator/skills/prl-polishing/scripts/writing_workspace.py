#!/usr/bin/env python3
"""Deterministic storage helpers for managed manuscript revision workspaces."""

from __future__ import annotations

import re
import shutil
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError as exc:  # pragma: no cover
    raise ImportError("writing_workspace requires PyYAML") from exc


PROJECT_FILE = "writing-project.yaml"
STYLE_FILE = Path("writing-style.md")
MATERIAL_DIR = Path(".research/writing-materials")
YAML_RECORD = re.compile(r"```yaml\n(.*?)\n```", re.DOTALL)


class WritingWorkspaceError(ValueError):
    """Raised when a managed writing workspace is unsafe or malformed."""


def _project_root(workspace: Path) -> Path:
    resolved = workspace.resolve()
    for parent in resolved.parents:
        if parent.name == '.research' and resolved.is_relative_to(parent / 'outputs'):
            return parent.parent
    raise WritingWorkspaceError('Writing workspace must be in selected-project/.research/outputs/; migrate the legacy layout explicitly')


def _root(path: Path) -> Path:
    resolved = path.resolve()
    _project_root(resolved)
    if not (resolved / PROJECT_FILE).is_file():
        raise WritingWorkspaceError(f"Missing {PROJECT_FILE}: {resolved}")
    return resolved


def _materials(root: Path) -> Path:
    project = _project_root(_root(root))
    library = project / MATERIAL_DIR
    if not library.resolve().is_relative_to(project):
        raise WritingWorkspaceError('Writing materials escape the selected project')
    return library


def load_project(root: Path) -> dict[str, Any]:
    """Load the writing-project state."""
    with (_root(root) / PROJECT_FILE).open("r", encoding="utf-8") as stream:
        return yaml.safe_load(stream) or {}


def _frontmatter_and_body(text: str) -> tuple[dict[str, Any], str]:
    if not text.startswith("---\n"):
        return {}, text
    parts = text.split("---\n", 2)
    if len(parts) != 3:
        return {}, text
    try:
        metadata = yaml.safe_load(parts[1])
    except yaml.YAMLError:
        return {}, text
    return metadata if isinstance(metadata, dict) else {}, parts[2].lstrip("\n")


def _material_metadata(path: Path) -> dict[str, Any]:
    """Read a bounded metadata header before selecting a body."""
    with path.open('r', encoding='utf-8') as stream:
        if stream.readline() != '---\n':
            return {}
        lines, size = [], 4
        for line in stream:
            size += len(line.encode())
            if size > 65536:
                return {}
            if line.rstrip() == '---':
                value = yaml.safe_load(''.join(lines))
                return value if isinstance(value, dict) else {}
            lines.append(line)
    return {}


def search_materials(root: Path, topics: list[str], *, limit: int = 8) -> list[dict[str, str]]:
    """Read relevant flat project materials; an index omission never hides a file."""
    library = _materials(root)
    clean_topics = [topic.strip().lstrip('#').casefold() for topic in topics if topic.strip()]
    if not clean_topics or limit < 1:
        return []
    ranked, other = [], []
    for path in sorted(library.glob('*.md')):
        if path.name == 'README.md' or path.is_symlink():
            continue
        try:
            metadata = _material_metadata(path)
        except (yaml.YAMLError, UnicodeError):
            metadata = {}
        tags = metadata.get('tags') or []
        if isinstance(tags, str):
            tags = [tags]
        if not isinstance(tags, (list, tuple)):
            tags = []
        tags = [str(tag) for tag in tags]
        title = str(metadata.get('title') or metadata.get('name') or path.stem)
        if any(topic in [tag.casefold() for tag in tags] for topic in clean_topics):
            rank, kind = 0, 'tag'
        elif any(topic in (path.name + ' ' + title).casefold() for topic in clean_topics):
            rank, kind = 1, 'title'
        elif any(topic in str(metadata.get('summary', '')).casefold() for topic in clean_topics):
            rank, kind = 2, 'summary'
        else:
            other.append((path, metadata, title, tags))
            continue
        ranked.append((rank, path.name, path, metadata, title, tags, kind))
    if not ranked:
        for path, metadata, title, tags in other:
            try:
                body = path.read_text(encoding='utf-8')
            except UnicodeError:
                continue
            if any(topic in body.casefold() for topic in clean_topics):
                ranked.append((3, path.name, path, metadata, title, tags, 'text'))
    result = []
    for _, _, path, metadata, title, tags, kind in sorted(ranked)[:limit]:
        _, body = _frontmatter_and_body(path.read_text(encoding='utf-8'))
        relative = '.research/writing-materials/' + path.name
        result.append({'item_key': str(metadata.get('item_key') or metadata.get('zotero_item_key') or ''),
                       'title': title, 'tags': ' '.join(tags), 'text': body,
                       'source_location': relative, 'match_kind': kind})
    return result


def _style_path(root: Path) -> Path:
    project = load_project(root)
    name = str(project.get('style_material') or STYLE_FILE)
    if Path(name).name != name or name in {'.', '..'}:
        raise WritingWorkspaceError('style_material must select a flat project writing-material filename')
    path = _materials(root) / name
    if path.is_symlink():
        raise WritingWorkspaceError('style material must be an ordinary project file')
    return path


def _habit_records(root: Path) -> list[dict[str, Any]]:
    path = _style_path(root)
    text = path.read_text(encoding="utf-8") if path.exists() else ""
    records = []
    for match in YAML_RECORD.finditer(text):
        value = yaml.safe_load(match.group(1)) or {}
        if isinstance(value, dict) and value.get("id"):
            records.append(value)
    return records


def load_active_habits(
    root: Path, *, section: str | None = None, language: str | None = None
) -> list[dict[str, str]]:
    """Return confirmed active habits applicable to a section and language."""
    active = []
    for record in _habit_records(root):
        if record.get("status") != "active":
            continue
        if section and record.get("scope", "all") not in {"all", section}:
            continue
        if language and record.get("language", "any") not in {"any", language}:
            continue
        active.append({key: str(value) for key, value in record.items()})
    return active


def confirm_habit(
    root: Path,
    habit: dict[str, str],
    *,
    confirmed_at: str,
    supersedes: str | None = None,
) -> str:
    """Persist one already user-confirmed habit and optionally supersede another."""
    root = _root(root)
    required = {"scope", "preference", "source_paragraph"}
    if any(not str(habit.get(field, "")).strip() for field in required):
        raise ValueError("Confirmed habit requires scope, preference, and source_paragraph")
    records = _habit_records(root)
    if supersedes:
        old = next((record for record in records if record.get("id") == supersedes), None)
        if old is None or old.get("status") != "active":
            raise ValueError(f"Cannot supersede inactive or missing habit: {supersedes}")
        old["status"] = "superseded"
    numbers = [int(match.group(1)) for record in records if (match := re.fullmatch(r"habit-(\d+)", str(record.get("id"))))]
    habit_id = f"habit-{max(numbers, default=0) + 1:04d}"
    record = {
        "id": habit_id,
        "scope": habit["scope"],
        "language": habit.get("language", "any"),
        "preference": habit["preference"],
        "avoid": habit.get("avoid", ""),
        "source_paragraph": habit["source_paragraph"],
        "confirmed_at": confirmed_at,
        "status": "active",
    }
    records.append(record)
    note_path = _style_path(root)
    note_path.parent.mkdir(parents=True, exist_ok=True)
    old_text = note_path.read_text(encoding='utf-8') if note_path.exists() else ('---\ncategory: 写作方法和素材\nsummary: 用户已确认的写作习惯及其实际来源。\ntags: [writing-style, confirmed-feedback]\n---\n\n# 写作风格笔记\n')
    if supersedes:
        for match in YAML_RECORD.finditer(old_text):
            value = yaml.safe_load(match.group(1)) or {}
            if isinstance(value, dict) and value.get('id') == supersedes:
                value['status'] = 'superseded'
                replacement = '```yaml\n' + yaml.safe_dump(value, sort_keys=False, allow_unicode=True).rstrip() + '\n```'
                old_text = old_text[:match.start()] + replacement + old_text[match.end():]
                break
    addition = '\n\n```yaml\n' + yaml.safe_dump(record, sort_keys=False, allow_unicode=True).rstrip() + '\n```\n'
    action = f'- {confirmed_at}: confirmed {habit_id}' + (f'; superseded {supersedes}' if supersedes else '') + '\n'
    temporary = note_path.with_suffix(".md.tmp")
    temporary.write_text(old_text + addition + action, encoding="utf-8")
    temporary.replace(note_path)
    return habit_id


def _managed_path(root: Path, relative: str) -> Path:
    root = _root(root)
    target = (root / relative).resolve()
    try:
        target.relative_to(root)
    except ValueError as exc:
        raise WritingWorkspaceError("Managed path escapes the writing workspace") from exc
    return target


def update_working_draft(root: Path, source: Path) -> Path:
    """Replace only the managed work draft from an explicit revision file."""
    if not source.is_file():
        raise FileNotFoundError(source)
    project = load_project(root)
    target = _managed_path(root, str(project["current_working_draft"]))
    temporary = target.with_suffix(target.suffix + ".tmp")
    shutil.copy2(source, temporary)
    temporary.replace(target)
    return target


def snapshot_working_draft(
    root: Path, *, timestamp: str, partial: bool = False
) -> Path:
    """Create a non-overwriting confirmed or explicitly partial snapshot."""
    project = load_project(root)
    source = _managed_path(root, str(project["current_working_draft"]))
    label = "_partial" if partial else ""
    target = _root(root) / "草稿" / "02-已确认版本" / (
        f"{source.stem}_{timestamp}{label}{source.suffix}"
    )
    if target.exists():
        raise FileExistsError(target)
    shutil.copy2(source, target)
    return target
