"""The caller's AGENTS.md is the only persistent project list."""
import hashlib
import os
import re
import tempfile
from dataclasses import dataclass
from pathlib import Path


HEADING = "## AO Projects"
TABLE = ["| Project | Root |", "| --- | --- |"]


@dataclass(frozen=True)
class Project:
    title: str
    root: Path

    @property
    def id(self):
        return hashlib.sha256(os.fsencode(self.root)).hexdigest()

    def public(self):
        return {"title": self.title, "id": self.id}


def project_root(value: str) -> Path:
    path = Path(value)
    if not path.is_absolute():
        raise ValueError(f"项目根目录须为绝对路径 {value}")
    root = path.resolve(strict=True)
    if not (root / "AGENTS.md").is_file():
        raise ValueError(f"项目缺少 AGENTS.md {root}")
    return root


def _section(lines):
    starts = [i for i, line in enumerate(lines) if line.strip() == HEADING]
    if len(starts) > 1:
        raise ValueError("AGENTS.md 中存在多个 AO Projects 小节")
    if not starts:
        return None
    start = starts[0] + 1
    end = next((i for i in range(start, len(lines))
                if re.match(r"^#{1,2}\s", lines[i])), len(lines))
    return start, end


def _parse(lines):
    section = _section(lines)
    if section is None:
        return [], None
    start, end = section
    rows = [(i, lines[i].strip()) for i in range(start, end) if lines[i].strip()]
    if not rows:
        return [], start
    if len(rows) < 2 or [row for _, row in rows[:2]] != TABLE:
        raise ValueError("AGENTS.md 中的 AO Projects 须使用 Project | Root 表格")
    projects = []
    for index, row in rows[2:]:
        fields = row.split("|")
        if len(fields) != 4 or fields[0] or fields[-1]:
            raise ValueError(f"AGENTS.md 第 {index + 1} 行的项目记录无效")
        title, path = (field.strip() for field in fields[1:3])
        if not title or not Path(path).is_absolute():
            raise ValueError(f"AGENTS.md 第 {index + 1} 行须提供项目名和绝对路径")
        project = Project(title, Path(path).resolve())
        if any(p.root == project.root or p.title == title for p in projects):
            raise ValueError(f"AGENTS.md 中存在重复项目 {title}")
        projects.append(project)
    return projects, rows[-1][0] + 1


def read(root):
    text = (root / "AGENTS.md").read_text(encoding="utf-8-sig")
    return _parse(text.splitlines())[0]


def add(root, target, title):
    file = root / "AGENTS.md"
    if file.is_symlink():
        raise ValueError(f"请直接编辑符号链接指向的文件 {file}")
    original = file.read_bytes()
    text = original.decode("utf-8")
    lines = text.removeprefix("\ufeff").splitlines()
    projects, insert = _parse(lines)
    title = (title or target.name).strip()
    if not title or any(char in title + str(target) for char in "|\n\r"):
        raise ValueError("项目名称和根目录须为单行表格字段")
    for project in projects:
        if project.root == target and project.title == title:
            return project
        if project.root == target or project.title == title:
            raise ValueError(f"项目名或目录已存在 {project.title} {project.root}")
    row = f"| {title} | {target} |"
    newline = "\r\n" if "\r\n" in text else "\n"
    if insert is None:
        prefix = "" if not text or text.endswith(newline * 2) else newline
        if text and not text.endswith(newline):
            prefix += newline
        replacement = text + prefix + newline.join([HEADING, "", *TABLE, row, ""])
    else:
        additions = [row] if insert > _section(lines)[0] else ["", *TABLE, row, ""]
        chunks = text.splitlines(keepends=True)
        before = "".join(chunks[:insert])
        if not before.endswith(newline):
            before += newline
        replacement = before + newline.join(additions) + newline + "".join(chunks[insert:])
    with tempfile.NamedTemporaryFile(dir=root, delete=False) as temp:
        temp.write(replacement.encode("utf-8"))
    pending = Path(temp.name)
    try:
        pending.chmod(file.stat().st_mode)
        if file.read_bytes() != original:
            raise ValueError("AGENTS.md 已被修改，请重试")
        pending.replace(file)
    finally:
        pending.unlink(missing_ok=True)
    return Project(title, target)
