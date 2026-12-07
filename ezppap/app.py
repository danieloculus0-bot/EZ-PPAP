"""Single-operator, loopback-only prototype. Project content stays in memory."""
from io import BytesIO
from pathlib import Path
from secrets import token_urlsafe, compare_digest
from threading import Lock
from flask import Flask, render_template, request, abort, send_file
from .recognition import inspect, ALIASES
from .profiles import Profiles
from .export import export
import json

def create_app(profile_root=None):
    app = Flask(__name__)
    app.config["MAX_CONTENT_LENGTH"] = 32_000_000
    profiles = Profiles(profile_root)
    state = {}
    lock = Lock()
    token = token_urlsafe(32)
    @app.before_request
    def local_only():
        if request.remote_addr not in ("127.0.0.1", "::1") or request.host.split(":")[0] not in ("127.0.0.1", "localhost"):
            abort(403)
        if request.method == "POST" and not compare_digest(request.form.get("token", ""), token):
            abort(403)
    @app.after_request
    def headers(response):
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Content-Security-Policy"] = "default-src 'self'; style-src 'self'; script-src 'self'; frame-ancestors 'none'; form-action 'self'"
        return response
    def view(error=None):
        return render_template("index.html", state=state, token=token, roles=ALIASES, error=error)
    @app.get("/")
    def index():
        with lock:
            return view()
    @app.post("/import")
    def import_book():
        with lock:
            try:
                f = request.files["workbook"]
                suffix = Path(f.filename).suffix.lower()
                if suffix not in (".xlsx", ".xlsm"):
                    raise ValueError("Select XLSX or XLSM.")
                data = f.read()
                report = inspect(data)
                mapping = profiles.load(report)
                state.clear()
                state.update(data=data, report=report, suffix=suffix, mapping=mapping, facts={}, evidence=[])
                return view()
            except Exception:
                return view("Import failed: unsupported, protected, malformed, or oversized workbook.")
    @app.post("/mapping")
    def mapping():
        with lock:
            try:
                mapping = json.loads(request.form["mapping"])
                if request.form.get("confirm") != "yes":
                    raise ValueError("Confirm mapping review.")
                state["mapping"] = profiles.save(state["report"], mapping)
                return view()
            except Exception:
                return view("Mapping not saved. Check roles, blank target cells, duplicates and confirmation.")
    @app.post("/evidence")
    def evidence():
        with lock:
            if not state:
                return view("Import a template first.")
            # Inventory only. Extraction and automated cross-document facts are next phase.
            import hashlib
            for f in request.files.getlist("evidence"):
                data = f.read()
                state["evidence"].append({"name": Path(f.filename).name, "bytes": len(data), "sha": hashlib.sha256(data).hexdigest()})
            return view()
    @app.post("/export")
    def export_book():
        with lock:
            try:
                if request.form.get("review") != "yes":
                    raise ValueError("Review required.")
                facts = {role: {"value": request.form.get(role, ""), "source": request.form.get(role + "_source", "")} for role in ALIASES}
                state["facts"] = facts
                result = export(state["data"], state["report"]["sha256"], state["mapping"], facts)
                return send_file(BytesIO(result), as_attachment=True, download_name="PPAP_review_required"+state["suffix"], mimetype="application/octet-stream")
            except Exception:
                return view("Export blocked. Confirm a mapping, supply sourced facts, and approve the draft export.")
    @app.post("/clear")
    def clear():
        with lock:
            state.clear()
            return view()
    return app

if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=8770, debug=False)
