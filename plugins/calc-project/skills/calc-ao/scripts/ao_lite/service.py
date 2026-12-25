"""Single-user loopback service. Browser capabilities are read-only per caller."""
import json
import re
import os
import secrets
import socket
import sqlite3
import tempfile
from collections import Counter
from pathlib import Path
from threading import Lock

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from . import API_VERSION, ontology, projects, records


FRONTEND = Path(__file__).resolve().parents[2] / "frontend"


class Caller(BaseModel):
    root: str


class Session(Caller):
    initialize: bool = True


class Addition(Caller):
    target: str
    name: str | None = None


class Selection(Caller):
    target: str | None = None


class Changes(Selection):
    updates: list[str]
    deletes: list[str]


def create_app(token, port, shutdown):
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    host = f"127.0.0.1:{port}"
    base = f"http://{host}"
    contexts = {}
    lock = Lock()

    @app.middleware("http")
    async def check_access(request: Request, call_next):
        headers = request.headers
        if headers.get("host") != host or headers.get("origin", base) != base:
            return JSONResponse({"detail": "仅接受本机同源访问"}, 403)
        if request.url.path.startswith("/api/"):
            if request.method == "GET" and request.url.path in ("/api/projects", "/api/snapshot", "/api/document"):
                context = headers.get("x-ao-context")
                if context not in contexts:
                    return JSONResponse({"detail": "请通过 calc-ao 重新打开页面"}, 403)
                request.state.root = contexts[context]
            elif not secrets.compare_digest(
                headers.get("authorization", "").encode(), f"Bearer {token}".encode()
            ):
                return JSONResponse({"detail": "无权访问 AO Lite 服务"}, 403)
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    @app.exception_handler(ValueError)
    @app.exception_handler(OSError)
    @app.exception_handler(sqlite3.Error)
    async def report_error(request, exc):
        return JSONResponse({"detail": str(exc)}, 400)

    @app.get("/api/health")
    def health():
        return {"pid": os.getpid(), "api_version": API_VERSION}

    @app.post("/api/stop")
    def stop():
        shutdown()
        return {"running": False}

    @app.post("/api/start")
    def start(caller: Session):
        root = projects.project_root(caller.root)
        with lock:
            try:
                listed = projects.read(root)
            except (ValueError, OSError) as error:
                if caller.initialize:
                    raise
                return {**health(), "running": True, "project_error": str(error)}
            if caller.initialize:
                records.initialize(root)
            context = next((key for key, path in contexts.items() if path == root), None)
            if context is None:
                context = secrets.token_hex(32)
                contexts[context] = root
        return {**health(), "running": True, "url": f"{base}/#{context}",
                "projects": [project.public() for project in listed]}

    @app.post("/api/add")
    def add(request: Addition):
        root = projects.project_root(request.root)
        target = projects.project_root(request.target)
        with lock:
            records.initialize(root)
            return projects.add(root, target, request.name).public()

    @app.get("/api/projects")
    def list_projects(request: Request):
        return {"projects": [project.public() for project in projects.read(request.state.root)]}

    def snapshot(root, source=None):
        with lock:
            return {**records.snapshot(root, source=source), "ontology": ontology.load(root)}

    def registered_source(root, *, key=None, name=None):
        for item in projects.read(root):
            if item.id == key or item.title == name:
                return item.root
        raise HTTPException(404, "该项目未列入当前 AGENTS.md")

    @app.get("/api/snapshot")
    def browser_snapshot(request: Request, project: str):
        return snapshot(request.state.root, registered_source(request.state.root, key=project))

    @app.get("/api/document")
    def document(request: Request, project: str, key: str, figure: str | None = None):
        root = request.state.root
        source = registered_source(root, key=project)
        with lock:
            nodes = records.snapshot(root, source=source)["nodes"]
        node = next((item for item in nodes if item["key"] == key), None)
        if not node or node["doc_path"].endswith("provenance.json"):
            raise HTTPException(404, "没有可查看的来源文档")
        path = source / node["doc_path"]
        try:
            records.check_document(source, node["doc_path"])
            if figure is not None:
                if path.name != "report.html" or not re.fullmatch(
                    r"figures/[^/\\:]+[.](?:png|jpe?g|gif|webp|svg)", figure, re.I
                ):
                    raise HTTPException(404, "无效的报告插图")
                image = path.parent / figure
                if image.resolve() != image or not image.is_file():
                    raise HTTPException(404, "未找到报告插图")
                return FileResponse(image, headers={"Content-Security-Policy": "sandbox; default-src 'none'"})
            return {"path": node["doc_path"], "line": node["source_line"],
                    "text": path.read_text(encoding="utf-8-sig")}
        except (OSError, ValueError):
            raise HTTPException(404, "来源文档不存在或无法读取") from None

    @app.post("/api/snapshot")
    def cli_snapshot(request: Selection):
        root = projects.project_root(request.root)
        if request.target is not None:
            return snapshot(root, registered_source(root, name=request.target))
        with lock:
            records.initialize(root)
        return snapshot(root)

    def summary(result):
        return {
            "counts": dict(Counter(node["kind"] for node in result["nodes"])),
            "edges": len(result["edges"]),
            "warnings": result["warnings"],
        }

    @app.post("/api/sync")
    def sync(request: Changes):
        root = projects.project_root(request.root)
        with lock:
            source = registered_source(root, name=request.target) if request.target is not None else None
            return summary(records.sync(root, request.updates, request.deletes, source=source))

    @app.post("/api/rebuild")
    def rebuild(caller: Selection):
        root = projects.project_root(caller.root)
        with lock:
            source = registered_source(root, name=caller.target) if caller.target is not None else None
            return summary(records.rebuild(root, source=source))

    @app.get("/")
    def page():
        return FileResponse(FRONTEND / "index.html")

    @app.get("/{asset}")
    def asset_file(asset: str):
        if asset not in ("app.js", "style.css", "vue.js", "source.html"):
            raise HTTPException(404)
        return FileResponse(FRONTEND / asset)

    if (FRONTEND / "assets").is_dir():
        app.mount("/assets", StaticFiles(directory=FRONTEND / "assets"))
    return app


def serve(token, state):
    if len(token) != 64:
        raise ValueError("AO Lite 服务缺少有效启动凭证")
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
        app = create_app(token, port, lambda: setattr(server, "should_exit", True))
        server = uvicorn.Server(uvicorn.Config(
            app, host="127.0.0.1", port=port, access_log=False, proxy_headers=False,
            server_header=False, ws="none",
        ))
        with tempfile.NamedTemporaryFile(dir=state.parent, delete=False) as temp:
            temp.write(json.dumps({"pid": os.getpid(), "port": port, "token": token}).encode())
        Path(temp.name).replace(state)
        try:
            server.run(sockets=[listener])
        finally:
            if state.exists() and json.loads(state.read_text(encoding="utf-8"))["token"] == token:
                state.unlink(missing_ok=True)
