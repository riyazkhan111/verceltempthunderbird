"""
Live shared Sales Persons list for the SimpliAxis Email Generator.

Stores [{name, region}] entries in sales_entries.json next to this file, so every
visitor of the page reads and writes the same list. The same name may exist once
per region (e.g. "Yash" in India/APAC and "Yash" in USA).

Register it in app.py (two lines):

    from salespeople_api import bp as sales_entries_bp
    app.register_blueprint(sales_entries_bp)

Endpoint: /api/sales-entries   (GET, POST, PATCH, DELETE)
"""
import json
import os
import re
import tempfile
import threading

from flask import Blueprint, jsonify, request

try:
    import fcntl            # Linux / macOS (PythonAnywhere, most servers)
except ImportError:         # Windows dev machine: thread lock only
    fcntl = None

bp = Blueprint("sales_entries", __name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "sales_entries.json")
LOCK_FILE = DATA_FILE + ".lock"
REGIONS = ("USA", "India/APAC", "MEA/Europe")

DEFAULT_ENTRIES = [
    {"name": "Vidya", "region": "India/APAC"},
    {"name": "Yash", "region": "India/APAC"},
    {"name": "Sunil", "region": "India/APAC"},
    {"name": "Abhishek", "region": "India/APAC"},
    {"name": "Akhilesh", "region": "MEA/Europe"},
    {"name": "Sampoorna", "region": "USA"},
    {"name": "Ahamed", "region": "USA"},
    {"name": "Vaibhav", "region": "USA"},
    {"name": "Debendra", "region": "USA"},
]

_thread_lock = threading.Lock()


class _FileLock:
    """Cross-thread and cross-process lock so two people saving at once don't clash."""

    def __enter__(self):
        _thread_lock.acquire()
        self._fh = None
        if fcntl:
            self._fh = open(LOCK_FILE, "w")
            fcntl.flock(self._fh, fcntl.LOCK_EX)
        return self

    def __exit__(self, *exc):
        if self._fh:
            fcntl.flock(self._fh, fcntl.LOCK_UN)
            self._fh.close()
        _thread_lock.release()


def _write(entries):
    fd, tmp = tempfile.mkstemp(dir=BASE_DIR, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as fh:
        json.dump(entries, fh, ensure_ascii=False, indent=2)
    os.replace(tmp, DATA_FILE)          # atomic swap


def _read():
    if not os.path.exists(DATA_FILE):
        _write(DEFAULT_ENTRIES)
        return [dict(e) for e in DEFAULT_ENTRIES]
    try:
        with open(DATA_FILE, encoding="utf-8") as fh:
            data = json.load(fh)
        return [e for e in data
                if isinstance(e, dict) and e.get("name") and e.get("region") in REGIONS]
    except (ValueError, OSError):
        return [dict(e) for e in DEFAULT_ENTRIES]


def _clean_name(value):
    value = re.sub(r"^@+", "", str(value or "").strip())
    value = value.replace("|", "")
    return re.sub(r"\s+", " ", value).strip()[:60]


def _same(a, b):
    return a.lower() == b.lower()


def _reply(entries, status=200):
    entries = sorted(entries, key=lambda e: (e["name"].lower(), e["region"]))
    resp = jsonify(entries=entries)
    resp.status_code = status
    resp.headers["Cache-Control"] = "no-store"
    return resp


def _error(message, status):
    resp = jsonify(error=message)
    resp.status_code = status
    return resp


@bp.route("/api/sales-entries", methods=["GET", "POST", "PATCH", "DELETE"])
def sales_entries():
    with _FileLock():
        entries = _read()
        if request.method == "GET":
            return _reply(entries)

        body = request.get_json(silent=True) or {}
        name = _clean_name(body.get("name"))
        region = body.get("region")
        if not name:
            return _error("Please enter name.", 400)
        if region not in REGIONS:
            return _error("Invalid region.", 400)

        if request.method == "POST":
            if any(_same(e["name"], name) and e["region"] == region for e in entries):
                return _error(f"{name} already exists in {region}.", 409)
            # keep the spelling already used for this name in another region
            for e in entries:
                if _same(e["name"], name):
                    name = e["name"]
                    break
            entries.append({"name": name, "region": region})
            _write(entries)
            return _reply(entries, 201)

        if request.method == "PATCH":
            new_region = body.get("new_region")
            if new_region not in REGIONS:
                return _error("Invalid region.", 400)
            target = next((e for e in entries
                           if _same(e["name"], name) and e["region"] == region), None)
            if not target:
                return _error("That sales person was not found (maybe someone deleted it).", 404)
            if any(_same(e["name"], name) and e["region"] == new_region for e in entries):
                return _error(f"{target['name']} already exists in {new_region}.", 409)
            target["region"] = new_region
            _write(entries)
            return _reply(entries)

        # DELETE
        kept = [e for e in entries
                if not (_same(e["name"], name) and e["region"] == region)]
        if len(kept) != len(entries):
            _write(kept)
        return _reply(kept)
