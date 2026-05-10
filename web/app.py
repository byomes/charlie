# Stage 5: Local review and approval web app

import subprocess
import sys
from pathlib import Path

from flask import Flask, jsonify, redirect, render_template, request, url_for

REPO_PATH = Path(r"C:\Users\billy\repos\charlie")
OUTPUTS_ROOT = REPO_PATH / "outputs"

CONTENT_TYPES = ["article", "subsplash", "chapter-seed", "social"]
EXTENSIONS = {"article": "md", "subsplash": "txt", "chapter-seed": "md", "social": "md"}

app = Flask(__name__, template_folder="templates")

# In-memory state for the current session — reset on app restart
_state: dict = {"sermon_date": None, "approved": set(), "rejected": set()}


def _latest_sermon_date() -> str | None:
    dates = sorted(
        [d.name for d in OUTPUTS_ROOT.iterdir() if d.is_dir()],
        reverse=True,
    )
    return dates[0] if dates else None


def _file_path(sermon_date: str, content_type: str) -> Path:
    ext = EXTENSIONS[content_type]
    return OUTPUTS_ROOT / sermon_date / f"{sermon_date}-{content_type}.{ext}"


def _git(args: list[str]) -> subprocess.CompletedProcess:
    cmd = "git " + subprocess.list2cmdline(args)
    return subprocess.run(
        cmd,
        cwd=str(REPO_PATH),
        capture_output=True,
        text=True,
        encoding="utf-8",
        shell=True,
    )


# ── Routes ────────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    sermon_date = _latest_sermon_date()
    if not sermon_date:
        return "<h2>No outputs found in the repo. Run the pipeline first.</h2>", 404

    if _state["sermon_date"] != sermon_date:
        _state["sermon_date"] = sermon_date
        _state["approved"] = set()
        _state["rejected"] = set()

    files = {}
    for ct in CONTENT_TYPES:
        p = _file_path(sermon_date, ct)
        files[ct] = p.read_text(encoding="utf-8") if p.exists() else None

    return render_template(
        "review.html",
        sermon_date=sermon_date,
        files=files,
        approved=list(_state["approved"]),
        rejected=list(_state["rejected"]),
        content_types=CONTENT_TYPES,
        all_approved=set(CONTENT_TYPES) == _state["approved"],
    )


@app.route("/save/<content_type>", methods=["POST"])
def save(content_type: str):
    if content_type not in CONTENT_TYPES:
        return jsonify({"error": "unknown content type"}), 400
    sermon_date = _state["sermon_date"]
    if not sermon_date:
        return jsonify({"error": "no active sermon"}), 400

    text = request.form.get("content", "")
    _file_path(sermon_date, content_type).write_text(text, encoding="utf-8")
    return jsonify({"ok": True})


@app.route("/approve/<content_type>", methods=["POST"])
def approve(content_type: str):
    if content_type not in CONTENT_TYPES:
        return jsonify({"error": "unknown content type"}), 400
    _state["approved"].add(content_type)
    _state["rejected"].discard(content_type)
    return jsonify({"ok": True, "approved": list(_state["approved"])})


@app.route("/reject/<content_type>", methods=["POST"])
def reject(content_type: str):
    if content_type not in CONTENT_TYPES:
        return jsonify({"error": "unknown content type"}), 400
    _state["rejected"].add(content_type)
    _state["approved"].discard(content_type)
    return jsonify({"ok": True, "rejected": list(_state["rejected"])})


@app.route("/publish", methods=["POST"])
def publish():
    sermon_date = _state["sermon_date"]
    if not sermon_date:
        return jsonify({"error": "no active sermon"}), 400
    if set(CONTENT_TYPES) != _state["approved"]:
        return jsonify({"error": "not all files approved"}), 400

    # Stage any edits made during review
    for ct in CONTENT_TYPES:
        rel = f"outputs/{sermon_date}/{sermon_date}-{ct}.{EXTENSIONS[ct]}"
        _git(["add", rel])

    commit_msg = f"Charlie: {sermon_date} -- approved"
    result = _git(["commit", "--allow-empty", "-m", commit_msg])
    if result.returncode != 0:
        return jsonify({"error": result.stderr.strip()}), 500

    push = _git(["push", "origin", "main"])
    if push.returncode != 0:
        return jsonify({"error": push.stderr.strip()}), 500

    return jsonify({"ok": True, "message": f"Published: {commit_msg}"})


if __name__ == "__main__":
    if not OUTPUTS_ROOT.exists():
        print(f"Error: outputs directory not found at {OUTPUTS_ROOT}")
        print("Make sure the repo is cloned at C:\\Users\\billy\\repos\\charlie")
        sys.exit(1)
    print("Charlie review app running at http://127.0.0.1:5000")
    app.run(debug=False, port=5000)
