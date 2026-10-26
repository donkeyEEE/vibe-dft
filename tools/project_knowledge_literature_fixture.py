"""Acquire explicit synthetic literature through the real read-only Zotero CLI seam."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import threading

ROOT = Path(__file__).resolve().parents[1]
PARENT = 'ABCD1234'
TEXTS = {
    'MAIN1111': 'Synthetic source, not a published paper. Define force F=-dE/dR. For E_new(R)=E(R)+C with C independent of R, dC/dR=0 and F_new=F. This is a mathematical statement; no numerical material calculation is reported.',
    'SUPP2222': 'Synthetic supplementary note. If the added offset depends on R, its derivative must be retained. A coordinate independent C(t) also has zero spatial derivative at fixed time. No claim that every time dependent observable is unchanged is made.',
}


def create():
    project = Path(tempfile.mkdtemp(prefix='literature-chain-', dir='/var/tmp'))
    files = ['writing-materials/research-writing.md']
    command = [sys.executable, str(ROOT / 'plugins/calc-project/skills/calc-setup/scripts/research_library.py'),
               'init', '--project-root', str(project), '--profile', 'writing', '--apply']
    for name in files:
        command += ['--file', name]
    subprocess.run(command, capture_output=True, check=True)
    responses = {
        "/api/": {"synthetic": True},
        '/api/users/0/items/' + PARENT: {'key': PARENT, 'data': {
            'itemType': 'journalArticle', 'title': 'Synthetic force and energy-offset source — behavior fixture',
            'creators': [{'firstName': 'Synthetic', 'lastName': 'Fixture'}], 'date': '2026',
            'abstractNote': TEXTS['MAIN1111'], 'publicationTitle': 'Unpublished synthetic test input', 'collections': [], 'DOI': ''}},
        '/api/users/0/items/' + PARENT + '/children': [
            {'key': key, 'data': {'itemType': 'attachment', 'contentType': 'application/pdf',
                                 'title': 'Main Text' if key.startswith('MAIN') else 'Supporting Information'}}
            for key in TEXTS],
    }
    for key, body in TEXTS.items():
        responses['/api/users/0/items/' + key + '/fulltext'] = {'content': body, 'indexedPages': 1, 'totalPages': 1}
    requests = []
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *_):
            pass
        def do_GET(self):
            path = self.path.partition('?')[0]
            requests.append({'method': 'GET', 'path': path})
            value = responses.get(path)
            self.send_response(200 if value is not None else 404)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(value).encode())
    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    artifacts = project.parent / (project.name + '-readonly-artifacts')
    try:
        doctor = subprocess.run([sys.executable, str(ROOT / 'plugins/paper-project/skills/get-zotero/scripts/zotero.py'),
                                 '--host', '127.0.0.1', '--port', str(server.server_port), 'doctor', '--json'],
                                capture_output=True, text=True)
        if doctor.returncode:
            raise RuntimeError(doctor.stdout + doctor.stderr)
        result = subprocess.run([sys.executable, str(ROOT / 'plugins/paper-project/skills/get-zotero/scripts/zotero.py'),
                                 '--host', '127.0.0.1', '--port', str(server.server_port),
                                 'content', PARENT, '--mode', 'auto', '--out-dir', str(artifacts)],
                                capture_output=True, text=True)
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
    finally:
        server.shutdown()
        server.server_close()
        worker.join()
    manifest = json.loads(result.stdout)
    assert manifest['schema_version'] == 1 and manifest['item_key'] == PARENT
    assert manifest['content']['kind'] == 'text-file'
    assert Path(manifest['content']['path']).is_file()
    (artifacts / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    (artifacts / 'requests.json').write_text(json.dumps(requests, indent=2) + '\n')
    return {'project': str(project), 'manifest': str(artifacts / 'manifest.json'), 'requests': requests,
            'doctor_exit': doctor.returncode, 'source_kind': 'explicit synthetic read-only local API; no real Zotero library or paper accessed'}


if __name__ == '__main__':
    print(json.dumps(create(), ensure_ascii=False))
