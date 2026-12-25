"""Extract the explicitly recorded fields from one research document."""
from __future__ import annotations

import json
import re
from html.parser import HTMLParser
from pathlib import PurePosixPath

def document_kind(path: str) -> str:
    rq = r"\.research/RQS/RQ-\d{3,}(?:-[^/]+)?"
    if re.fullmatch(rq + r"/RQ\.md", path):
        return "rq"
    if re.fullmatch(rq + r"/specs/SPEC-\d{3,}(?:-[^/]+)?\.md", path):
        return "spec"
    if re.fullmatch(r"\.research/outputs/results-[^/]+/(report\.html|provenance\.json)", path):
        return PurePosixPath(path).name
    raise ValueError(f"非科研记录路径 {path}")


def relative(value: str) -> str:
    value = value.replace("\\", "/")
    path = PurePosixPath(value)
    if not value or path.is_absolute() or ".." in path.parts or ":" in value or path.name == "":
        raise ValueError(f"无效相对路径 {value!r}")
    return path.as_posix()


def _field(lines: list[str], label: str, start: int, end: int) -> str:
    values = [line.partition(":")[2].strip() for line in lines[start:end]
              if line.startswith(label + ":")]
    if not values and label in ("Status", "Path", "Blocked by", "RQ"):
        return ""
    if len(values) != 1:
        raise ValueError(f"第 {start + 1} 行起，{label} 字段缺失或重复")
    return values[0]


def _summary(lines: list[str], kind: str) -> str:
    section = "## 问题" if kind == "rq" else "## 判断"
    starts = [i for i, line in enumerate(lines) if line.strip() == section]
    if not starts:
        return None
    if len(starts) > 1:
        raise ValueError(f"第 {starts[1] + 1} 行，{section} 重复")
    body = []
    for line in lines[starts[0] + 1:]:
        if line.startswith("##") or (kind == "rq" and line.startswith("Boundary:")):
            break
        body.append(line)
    return "\n".join(body).strip()


def _node(kind, key, title, status, path, line, **fields):
    return dict(kind=kind, key=key, id=key.split("/")[-1], title=title, status=status,
                doc_path=path, source_line=line, **fields)


def _runs(lines, start, end, task, path):
    header = ["Run", "Status", "Current", "Path", "Result"]
    in_table = False
    seen_table = False
    current_seen = False
    for index in range(start, end):
        line = lines[index].strip()
        if not line.startswith("|"):
            if re.match(r"RUN-\d+\s*\|", line):
                raise ValueError(f"第 {index + 1} 行 {task['key']} Run 行缺少分隔符")
            in_table = False
            continue
        cells = [cell.strip() for cell in re.split(r"(?<!\\)\|", line[1:].removesuffix("|"))]
        if cells == header:
            if seen_table:
                raise ValueError(f"第 {index + 1} 行 {task['key']} 重复 Run 表")
            in_table = True
            seen_table = True
            continue
        if not in_table and not cells[0].startswith(("Run", "RUN-")):
            continue
        if all(re.fullmatch(r":?-{3,}:?", cell) for cell in cells):
            continue
        if (not in_table or len(cells) != 5 or not re.fullmatch(r"RUN-\d{3,}", cells[0])
                or cells[2] not in {"yes", "no"}):
            raise ValueError(f"第 {index + 1} 行 {task['key']} Run 表格式错误")
        run_id, status, current, directory, result = cells
        if current == "yes" and current_seen:
            raise ValueError(f"第 {index + 1} 行 {task['key']} 有多个 current Run")
        current_seen |= current == "yes"
        data_path = f"{task['data_path']}/{relative(directory)}" if task["data_path"] and directory else None
        yield _node("run", f"{task['key']}/{run_id}", "", status, path, index + 1,
                    parent_key=task["key"], data_path=data_path, current=current == "yes",
                    summary="" if result == "—" else result,
                    **{name: f"{data_path}/{name}" if data_path else None for name in ("inputs", "outputs", "logs")})


def markdown(path: str, text: str, kind: str):
    lines = text.splitlines()
    title = next((i for i, line in enumerate(lines) if line.startswith("# ")), None)
    if title is None or not lines[title][2:].strip():
        raise ValueError("第 1 行起缺少标题")
    end = next((i for i, line in enumerate(lines) if line.startswith("##")), len(lines))
    parts = PurePosixPath(path).parts
    rq_id = "-".join(parts[2].split("-", 2)[:2])
    identifier = _field(lines, "ID", 0, end)
    expected = rq_id if kind == "rq" else "-".join(parts[-1][:-3].split("-", 2)[:2])
    if identifier != expected:
        raise ValueError(f"ID {identifier!r} 与路径标识 {expected} 不一致")
    key = rq_id if kind == "rq" else f"{rq_id}/{identifier}"
    status = _field(lines, "Status", 0, end)
    summary = _summary(lines, kind)
    node = _node(kind, key, lines[title][2:].strip(), status, path, title + 1,
                 summary=summary or "")
    if summary is None:
        section = "问题" if kind == "rq" else "判断"
        node["summary_warning"] = f"缺少「{section}」节，摘要留空"
    if kind == "rq":
        return [node], []
    if _field(lines, "RQ", 0, end) not in ("", "../RQ.md"):
        raise ValueError(f"{key} 的 RQ 链接与所属目录不符")
    node["parent_key"] = rq_id
    nodes = [node]
    dependencies = []
    tasks = []
    task_section = False
    for index, line in enumerate(lines):
        if line.startswith("## "):
            task_section = line.strip() == "## 任务"
        if re.match(r"^### TASK-\d+[:：]", line):
            tasks.append(index)
        elif task_section and line.startswith("### "):
            raise ValueError(f"第 {index + 1} 行任务标题错误")
        elif line.startswith("### TASK-") and ":" in line:
            raise ValueError(f"第 {index + 1} 行任务标识错误")
    for start in tasks:
        end = next((i for i in range(start + 1, len(lines))
                    if re.match(r"^#{1,3} ", lines[i])), len(lines))
        match = re.fullmatch(r"### (TASK-\d{3,})[:：]\s*(.+)", lines[start])
        if not match or not match[2].strip():
            raise ValueError(f"第 {start + 1} 行任务标题错误")
        task_id, task_title = match.groups()
        task_key = f"{key}/{task_id}"
        status = _field(lines, "Status", start, end)
        directory = _field(lines, "Path", start, end)
        task = _node("task", task_key, task_title.strip(), status, path, start + 1,
                     parent_key=key, data_path=f"原始数据/{relative(directory)}" if directory else None)
        nodes.append(task)
        blocked = _field(lines, "Blocked by", start, end)
        for target in re.split(r"[\s,，、]+", blocked.strip()) if blocked else []:
            if not re.fullmatch(r"TASK-\d{3,}", target):
                raise ValueError(f"第 {start + 1} 行 {task_key} 依赖错误 {target!r}")
            dependencies.append((task_key, f"{key}/{target}"))
        nodes.extend(_runs(lines, start + 1, end, task, path))
    return nodes, dependencies


class _Title(HTMLParser):
    def __init__(self):
        super().__init__()
        self.in_title = False
        self.title = ""
        self.line = None

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.in_title = True
            self.line = self.getpos()[0]

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def report_title(text: str) -> tuple[str, int]:
    parser = _Title()
    parser.feed(text)
    parser.close()
    if not parser.title.strip() or parser.in_title:
        raise ValueError("report.html 缺少完整的 title")
    return parser.title.strip(), parser.line


def _references(value):
    if isinstance(value, dict):
        for name, item in value.items():
            yield from _references(name)
            yield from _references(item)
    elif isinstance(value, list):
        for item in value:
            yield from _references(item)
    elif isinstance(value, str):
        match = re.search(r"(?:^|/)(RQ-\d{3,})(?:-[^/]+)?/(?:specs/)?(SPEC-\d{3,})(?=$|[-./])",
                          value.replace("\\", "/"))
        if match:
            yield f"{match[1]}/{match[2]}"
        elif re.fullmatch(r"RQ-\d{3,}(?:-[^/]+/RQ\.md)?", value) or value.endswith("/RQ.md"):
            rq = re.search(r"(?:^|/)(RQ-\d{3,})(?=$|[-/])", value)
            if rq:
                yield rq[1]
        elif re.fullmatch(r"SPEC-\d{3,}", value):
            yield value


def report_references(text: str) -> list[str]:
    data = json.loads(text)
    if not isinstance(data, dict):
        raise ValueError("provenance.json 顶层须为对象")
    return sorted(set(_references(data)))
