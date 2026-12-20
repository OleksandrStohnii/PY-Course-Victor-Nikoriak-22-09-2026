"""TaskFlow stub for lesson 33 -- a bench for seeing real status lines and headers.

It is not our API (that is built in the DRF lesson). It knows only /projects, but properly:
201 with Location, 204 without a body, 405 with Allow, 400 next to 422.
Standard library only: no pip install needed.

    python demo_api.py                     # http://127.0.0.1:8027, Ctrl+C to stop
    curl -i http://127.0.0.1:8027/projects

Two places where this stub is stricter than real life:
  * PUT is implemented literally: a field you did not send becomes null. A real framework with
    required fields usually refuses such a PUT with 422 instead. Either way: PUT needs the whole resource.
  * Location on 201 is a rule of our contract; HTTP itself does not oblige a server to send it.

Data lives in memory; restart = clean state.
"""
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST, PORT = "127.0.0.1", 8027
FIELDS = ("name", "slug")
# RFC 9110 names 422 "Unprocessable Content"; Python before 3.13 still says "Unprocessable Entity".
REASONS = {422: "Unprocessable Content"}


class Store:
    def __init__(self):
        self.projects = {}
        self.next_id = 1
        self.lock = threading.Lock()

    def create(self, data):
        with self.lock:
            project = {"id": self.next_id, **{field: data.get(field) for field in FIELDS}}
            self.projects[self.next_id] = project
            self.next_id += 1
            return project


STORE = Store()


def error(code, message, details=None):
    body = {"error": {"code": code, "message": message}}
    if details:
        body["error"]["details"] = details
    return body


def validate(data, partial):
    """Return a list of {"field", "message"} problems. partial=True for PATCH: only sent fields."""
    problems = []
    for field, value in data.items():
        if field not in FIELDS:
            problems.append({"field": field, "message": "unknown field"})
        elif field == "name" and not isinstance(value, str):
            problems.append({"field": "name", "message": "must be a string"})
        elif field == "slug" and value is not None and not isinstance(value, str):
            problems.append({"field": "slug", "message": "must be a string or null"})
    if not partial and "name" not in data:
        problems.insert(0, {"field": "name", "message": "is required"})
    return problems


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "TaskFlowStub/1.0"

    # ------------------------------------------------------------ plumbing

    def send_json(self, status, body, headers=()):
        payload = json.dumps(body, indent=2, ensure_ascii=False).encode("utf-8")
        self.send_response(status, REASONS.get(status))
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        for name, value in headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(payload)

    def send_empty(self, status):
        self.send_response(status)
        self.end_headers()

    def read_json(self):
        """Return (data, None) or (None, error body for 400)."""
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return None, error("malformed_json", "The request body is not valid JSON.")
        if not isinstance(data, dict):
            return None, error("malformed_json", "The request body must be a JSON object.")
        return data, None

    def route(self):
        """Return ("collection", None), ("item", id) or (None, None)."""
        path = self.path.split("?", 1)[0].rstrip("/") or "/"
        parts = [p for p in path.split("/") if p]
        if parts == ["projects"]:
            return "collection", None
        if len(parts) == 2 and parts[0] == "projects" and parts[1].isdigit():
            return "item", int(parts[1])
        return None, None

    def not_allowed(self, allow):
        self.send_json(405, error("method_not_allowed", f"{self.command} is not allowed here."),
                       headers=[("Allow", allow)])

    def log_message(self, fmt, *args):
        pass                                     # keep the terminal for the students' curl

    # ------------------------------------------------------------ methods

    def handle_any(self):
        kind, project_id = self.route()
        if kind is None:
            return self.send_json(404, error("not_found", "No such resource."))
        if kind == "collection":
            handler = {"GET": self.list_projects, "POST": self.create_project}.get(self.command)
            return handler() if handler else self.not_allowed("GET, POST")
        handler = {"GET": self.read_project, "PUT": self.replace_project,
                   "PATCH": self.update_project, "DELETE": self.delete_project}.get(self.command)
        if not handler:
            return self.not_allowed("GET, PUT, PATCH, DELETE")
        if project_id not in STORE.projects:
            return self.send_json(404, error("not_found", f"Project {project_id} does not exist."))
        return handler(project_id)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = handle_any

    def list_projects(self):
        items = list(STORE.projects.values())
        self.send_json(200, {"count": len(items), "results": items})

    def create_project(self):
        data, bad = self.read_json()
        if bad:
            return self.send_json(400, bad)
        problems = validate(data, partial=False)
        if problems:
            return self.send_json(422, error("validation_failed", "Some fields are invalid.", problems))
        project = STORE.create(data)
        self.send_json(201, project, headers=[("Location", f"/projects/{project['id']}")])

    def read_project(self, project_id):
        self.send_json(200, STORE.projects[project_id])

    def replace_project(self, project_id):
        data, bad = self.read_json()
        if bad:
            return self.send_json(400, bad)
        problems = validate(data, partial=True)  # literal PUT: a missing field simply becomes null
        if problems:
            return self.send_json(422, error("validation_failed", "Some fields are invalid.", problems))
        project = {"id": project_id, **{field: data.get(field) for field in FIELDS}}
        STORE.projects[project_id] = project
        self.send_json(200, project)

    def update_project(self, project_id):
        data, bad = self.read_json()
        if bad:
            return self.send_json(400, bad)
        problems = validate(data, partial=True)
        if problems:
            return self.send_json(422, error("validation_failed", "Some fields are invalid.", problems))
        STORE.projects[project_id].update(data)
        self.send_json(200, STORE.projects[project_id])

    def delete_project(self, project_id):
        del STORE.projects[project_id]
        self.send_empty(204)


def start_server(port=PORT):
    """Start in a background thread (for a notebook or a test). Returns (base URL, server)."""
    server = ThreadingHTTPServer((HOST, port), Handler)   # port=0: any free port
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return f"http://{HOST}:{server.server_address[1]}", server


if __name__ == "__main__":
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    print(f"TaskFlow stub listening on http://{HOST}:{PORT} -- Ctrl+C to stop", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
