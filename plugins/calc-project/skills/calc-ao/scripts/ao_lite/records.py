"""Project-local, transactional projection of authoritative research documents."""
from __future__ import annotations

from contextlib import closing, contextmanager
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path, PurePosixPath
import sqlite3
import stat

from .record_parser import document_kind, markdown, relative, report_references, report_title

TABLES = {
    "rq": "research_question", "spec": "specification", "task": "task",
    "run": "calculation_run", "report": "report",
}
PARENTS = {
    "spec": ("research_question", "has_spec"),
    "task": ("specification", "has_task"),
    "run": ("task", "has_run"),
}
LINKS = {
    "task_dependency": ("task", "task", "depends_on"),
    "report_rq": ("report", "research_question", "references"),
    "report_spec": ("report", "specification", "references"),
}
COMMON = """
    project_root TEXT NOT NULL, key TEXT NOT NULL, id TEXT NOT NULL, title TEXT NOT NULL DEFAULT '',
    status TEXT NOT NULL DEFAULT '', summary TEXT NOT NULL DEFAULT '',
    doc_path TEXT NOT NULL, source_line INTEGER, data_path TEXT,
    current INTEGER NOT NULL DEFAULT 0 CHECK(current IN (0, 1))
"""
EXTRA = {
    "rq": ", summary_warning TEXT",
    "spec": ", summary_warning TEXT",
    "run": ", inputs TEXT, outputs TEXT, logs TEXT",
    "report": ", provenance_path TEXT, reference_keys TEXT NOT NULL DEFAULT '[]'",
}


def _database(root):
    root = Path(root).resolve(strict=True)
    if not root.is_dir() or not (root / ".research").is_dir():
        raise ValueError(f"{root} 缺少项目 .research 目录")
    db = root / ".research/ao/research.db"
    if any(path.is_symlink() for path in (db, db.parent, db.parent.parent)):
        raise ValueError(f"{db} 禁止通过符号链接访问项目库")
    return db


@contextmanager
def _connection(root, *, write):
    try:
        path = _database(root)
        if write:
            path.parent.mkdir(exist_ok=True)
        mode = "rwc" if write else "ro"
        with closing(sqlite3.connect(f"{path.as_uri()}?mode={mode}", uri=True)) as db:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys = ON")
            with db:
                db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
                yield db
    except (OSError, sqlite3.Error) as error:
        raise ValueError(f"{root} 项目库访问失败 {error}") from error


def _schema(db):
    # Upgrade the caller's existing single-project projection atomically.
    cols = {row[1] for row in db.execute("PRAGMA table_info(research_question)")}
    legacy = cols and "project_root" not in cols
    if legacy:
        db.execute("DROP INDEX IF EXISTS current_run")
        for table in (*TABLES.values(), *LINKS):
            db.execute(f"ALTER TABLE {table} RENAME TO old_{table}")
    for kind, table in TABLES.items():
        fields = COMMON + EXTRA.get(kind, "")
        if kind in PARENTS:
            fields += ", parent_key TEXT NOT NULL"
        db.execute(f"CREATE TABLE IF NOT EXISTS {table} ({fields}, PRIMARY KEY(project_root, key))")
    for table, (source, target, _) in LINKS.items():
        db.execute(f"""CREATE TABLE IF NOT EXISTS {table} (
            project_root TEXT NOT NULL, source TEXT NOT NULL, target TEXT NOT NULL,
            FOREIGN KEY(project_root, source) REFERENCES {source}(project_root, key) DEFERRABLE INITIALLY DEFERRED,
            PRIMARY KEY(project_root, source, target))""")
    db.execute("""CREATE UNIQUE INDEX IF NOT EXISTS current_run
                  ON calculation_run(project_root, parent_key) WHERE current=1""")
    if legacy:
        for table in (*TABLES.values(), *LINKS):
            db.execute(f"INSERT INTO {table} SELECT '', * FROM old_{table}")
        for table in (*LINKS, *reversed(TABLES.values())):
            db.execute(f"DROP TABLE old_{table}")


def initialize(root: Path):
    with _connection(root, write=True) as db:
        _schema(db)


def _entries(directory):
    if directory.is_symlink():
        raise ValueError(f"{directory} 包含符号链接")
    try:
        return sorted(directory.iterdir())
    except FileNotFoundError:
        return []


def _discover(root):
    paths = []
    for rq in _entries(root / ".research/RQS"):
        if rq.name.startswith("RQ-"):
            if rq.is_symlink():
                raise ValueError(f"{rq} 包含符号链接")
            if (rq / "RQ.md").exists():
                paths.append(rq / "RQ.md")
            paths.extend(spec for spec in _entries(rq / "specs")
                         if spec.name.startswith("SPEC-") and spec.suffix == ".md")
    for report in _entries(root / ".research/outputs"):
        if report.name.startswith("results-"):
            paths.extend(path for path in _entries(report)
                         if path.name in ("report.html", "provenance.json"))
    return [path.relative_to(root).as_posix() for path in paths]


def check_document(root, path, deleted=False):
    if relative(path) != path:
        raise ValueError(f"请使用规范的项目相对路径 {path}")
    kind = document_kind(path)
    cursor = root
    for part in PurePosixPath(path).parts:
        cursor /= part
        try:
            mode = cursor.lstat().st_mode
        except FileNotFoundError:
            if deleted:
                return kind
            raise ValueError(f"{path} 来源不存在") from None
        if stat.S_ISLNK(mode):
            raise ValueError(f"{path} 包含符号链接")
    if deleted:
        raise ValueError(f"{path} 仍存在，无法确认删除")
    if not stat.S_ISREG(mode):
        raise ValueError(f"{path} 不是常规文件")
    return kind


def _remove(db, kind, path):
    if kind == "rq":
        db.execute("DELETE FROM research_question WHERE project_root=scope() AND doc_path=?", (path,))
    elif kind == "spec":
        db.execute("DELETE FROM task_dependency WHERE project_root=scope() AND source IN (SELECT key FROM task WHERE project_root=scope() AND doc_path=?)", (path,))
        for table in ("calculation_run", "task", "specification"):
            db.execute(f"DELETE FROM {table} WHERE project_root=scope() AND doc_path=?", (path,))
    elif kind == "report.html":
        db.execute("UPDATE report SET title='', source_line=NULL WHERE project_root=scope() AND doc_path=?", (path,))
    else:
        db.execute("UPDATE report SET provenance_path=NULL, reference_keys='[]' WHERE project_root=scope() AND provenance_path=?", (path,))


def _save_report(db, path, kind, text):
    directory = PurePosixPath(path).parent
    key = directory.name
    db.execute("INSERT OR IGNORE INTO report(project_root, key, id, doc_path) VALUES (scope(), ?, ?, ?)",
               (key, key, str(directory / "report.html")))
    if kind == "report.html":
        title, line = report_title(text)
        db.execute("UPDATE report SET title=?, source_line=? WHERE project_root=scope() AND key=?", (title, line, key))
    else:
        refs = json.dumps(report_references(text))
        db.execute("UPDATE report SET reference_keys=?, provenance_path=? WHERE project_root=scope() AND key=?", (refs, path, key))


def _save(db, path, kind, text):
    if kind not in ("rq", "spec"):
        _save_report(db, path, kind, text)
        return
    nodes, dependencies = markdown(path, text, kind)
    for node in nodes:
        table = TABLES[node.pop("kind")]
        columns = ", ".join(node)
        placeholders = ", ".join("?" for _ in node)
        try:
            db.execute(f"INSERT INTO {table} (project_root, {columns}) VALUES (scope(), {placeholders})", tuple(node.values()))
        except sqlite3.IntegrityError as error:
            raise ValueError(f"第 {node['source_line']} 行 {node['key']} 重复或不合法 {error}") from error
    db.executemany("INSERT INTO task_dependency VALUES (scope(), ?, ?)", dependencies)


def _resolve_references(db):
    db.execute("DELETE FROM report WHERE project_root=scope() AND source_line IS NULL AND provenance_path IS NULL")
    for table, target in (("report_rq", "research_question"), ("report_spec", "specification")):
        db.execute(f"DELETE FROM {table} WHERE project_root=scope()")
        db.execute(f"""INSERT INTO {table}(project_root, source, target)
            SELECT scope(), report.key, item.value FROM report, json_each(report.reference_keys) AS item
            JOIN {target} ON {target}.key = item.value AND {target}.project_root=scope()
            WHERE report.project_root=scope()""")


def _apply(db, root, updates, deletes):
    paths = [*updates, *deletes]
    if len(set(paths)) != len(paths):
        raise ValueError("同步路径重复或同时列为更新和删除")
    for path in deletes:
        _remove(db, check_document(root, path, True), path)
    notices = []
    for path in updates:
        # One unfinished document must not block the other requested updates.
        kind = check_document(root, path, False)
        db.execute("SAVEPOINT document")
        try:
            text = (root / path).read_text(encoding="utf-8-sig")
            _remove(db, kind, path)
            _save(db, path, kind, text)
        except (OSError, ValueError, sqlite3.IntegrityError) as error:
            db.execute("ROLLBACK TO document")
            notices.append(f"{path} 未导入，{error}")
        finally:
            db.execute("RELEASE document")
    _resolve_references(db)
    return notices


def _scope(db, root, source):
    # Empty scope denotes the caller itself, including after moving its directory.
    key = "" if source is None or source == root else str(source)
    db.create_function("scope", 0, lambda: key, deterministic=True)


def _refresh(root, updates, deletes, *, full, source):
    root = Path(root)
    documents = source or root
    try:
        with _connection(root, write=True) as db:
            _scope(db, root, source)
            _schema(db)
            research = documents / ".research"
            if not research.is_dir() or research.is_symlink():
                raise ValueError(f"无法读取来源目录 {research}")
            notices = []
            if full:
                updates = _discover(documents)
                for table in (*LINKS, *TABLES.values()):
                    db.execute(f"DELETE FROM {table} WHERE project_root=scope()")
            if updates or deletes or full:
                notices = _apply(db, documents, updates, deletes)
            result = _snapshot(db)
            result["warnings"].extend(notices)
    except ValueError as error:
        scope = "完整重建" if full else ", ".join([*updates, *deletes])
        raise ValueError(f"{documents} 同步失败 {error}。未提交范围 {scope}") from error
    return result


def rebuild(root: Path, *, source=None) -> dict:
    return _refresh(root, [], [], full=True, source=source)


def sync(root: Path, updates: list[str], deletes: list[str], *, source=None) -> dict:
    return _refresh(root, updates, deletes, full=False, source=source)


def _snapshot(db):
    nodes = []
    edges = []
    warnings = []
    for kind, table in TABLES.items():
        for row in db.execute(f"SELECT * FROM {table} WHERE project_root=scope() ORDER BY key"):
            node = dict(row)
            node.pop("project_root")
            node["kind"] = kind
            node["current"] = bool(node["current"])
            nodes.append(node)
            if node.get("summary_warning"):
                warnings.append(f"{node['doc_path']} 第 {node['source_line']} 行 "
                                f"{node['key']} {node['summary_warning']}")
            if kind in PARENTS:
                edges.append(dict(source=node["parent_key"], target=node["key"], relation=PARENTS[kind][1]))
    for table, (_, _, relation) in LINKS.items():
        for source, target in db.execute(f"SELECT source, target FROM {table} WHERE project_root=scope() ORDER BY source, target"):
            edges.append(dict(source=source, target=target, relation=relation))
    keys = {node["key"] for node in nodes}
    visible = []
    ordering = TopologicalSorter()
    for edge in edges:
        source, target = edge["source"], edge["target"]
        if source not in keys or target not in keys:
            warnings.append(f"{source} → {target} 关联暂缺")
            continue
        if edge["relation"] == "depends_on":
            ordering.add(source, target)
        visible.append(edge)
    try:
        ordering.prepare()
    except CycleError as error:
        warnings.append("任务依赖成环 " + " → ".join(error.args[1]))
    for node in nodes:
        if node["kind"] == "report":
            refs = json.loads(node.pop("reference_keys"))
            node["unverified"] = [ref for ref in refs if ref not in keys]
            for ref in node["unverified"]:
                warnings.append(f"{node['provenance_path']} {node['key']} 引用 {ref} 未核实")
            if node["source_line"] is None:
                node["doc_path"] = node["provenance_path"]
    return {"nodes": nodes, "edges": visible, "warnings": warnings}


def snapshot(root: Path, *, source=None) -> dict:
    with _connection(root, write=False) as db:
        _scope(db, root, source)
        return _snapshot(db)
