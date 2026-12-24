#!/usr/bin/env python3
"""Local website for the study. Start it with:  python3 site/serve.py

- Listens on this computer only (127.0.0.1).
- Read-only: it never changes the project files or the checked-out branch.
- Uses only what comes with Python, and does no work while no page is open.
"""
import hashlib
import json
import re
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

PORT = 8447
SITE = Path(__file__).resolve().parent
REPO = SITE.parent
REF = "refs/site/main"   # our own bookmark of GitHub's main; no other session uses it
FETCH_EVERY = 60         # seconds, and only while a page is open

TEXT = {
    "status": "STATUS.md",
    "log": "LOG.md",
    "costs": "COSTS.md",
    "start": "research/START-HERE.md",
    "plan": "research/step2-plan.md",
    "run01": "results/run-01/notes.md",
    "step1": "results/step-01/README.md",
}
STATIC = {
    "/": ("index.html", "text/html; charset=utf-8"),
    "/style.css": ("style.css", "text/css; charset=utf-8"),
    "/app.js": ("app.js", "text/javascript; charset=utf-8"),
}
IMAGE = re.compile(r"^(previews|results)/[\w./-]+\.png$")
STEP2_NOTES = re.compile(r"^results/step-02[\w-]*/(README|notes)\.md$")

# Hidden before any text leaves the server.
REDACT = [
    (re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.S), "[hidden]"),
    (re.compile(r"\b(?:hf_|gh[pousr]_|github_pat_|rpa_|sk-|AKIA|xox[a-z]-)[A-Za-z0-9_-]{12,}"), "[hidden]"),
    (re.compile(r"(?i)\b((?:api[_-]?key|token|secret|password)\s*[=:]\s*)[^\s`]+"), r"\1[hidden]"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+"), "[hidden]"),
    (re.compile(r"(?<![\w.])(?:file://)?(?:~|/Users/|/home/|/root/|/private/|/workspace/|/var/|/tmp/)(?:(?<=~)/|(?<=/))[^\s`)\]|,;]*"), "[private folder]"),
    (re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b"), "[hidden]"),
    # Runpod Pod ids: 14 lowercase letters and digits
    (re.compile(r"(?<![\w/.-])(?=[a-z]*\d)(?=\d*[a-z])[a-z0-9]{14}(?![\w/.-]*[\w/])"), "[Pod id hidden]"),
]


def clean(text):
    for pattern, new in REDACT:
        text = pattern.sub(new, text)
    return text


def git(*args, timeout=10):
    """Run git; return its output as bytes, or None if it failed."""
    try:
        r = subprocess.run(["git", "-C", str(REPO), *args], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, timeout=timeout,
                           env={**__import__("os").environ, "GIT_TERMINAL_PROMPT": "0", "GIT_OPTIONAL_LOCKS": "0"})
        return r.stdout if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


_fetch_lock = threading.Lock()
_last_fetch = 0.0


def fetch_soon():
    """Look for new pushes in the background. Only moves our own bookmark."""
    global _last_fetch
    if time.time() - _last_fetch < FETCH_EVERY or not _fetch_lock.acquire(blocking=False):
        return
    _last_fetch = time.time()

    def work():
        try:
            git("fetch", "--quiet", "--no-tags", "--no-write-fetch-head", "--no-auto-maintenance",
                "--refmap=", "origin", "+refs/heads/main:" + REF, timeout=30)
        finally:
            _fetch_lock.release()
    threading.Thread(target=work, daemon=True).start()


class Repo:
    """The newest version of each file: this folder, or GitHub's copy if that is ahead."""

    def __init__(self):
        self.newer, self.gone = set(), set()
        if git("merge-base", "--is-ancestor", "HEAD", REF) is None:
            return  # no bookmark yet, or local commits not pushed: use this folder
        changed = self._names(git("diff", "--name-status", "--no-renames", "-z", "HEAD", REF))
        if not changed:
            return
        edited = set((git("diff", "--name-only", "-z", "HEAD") or b"").decode().split("\0"))
        for state, name in changed:
            if name not in edited:
                (self.gone if state == "D" else self.newer).add(name)

    @staticmethod
    def _names(raw):
        parts = (raw or b"").decode().split("\0")
        return list(zip(parts[0::2], parts[1::2]))

    def read(self, name):
        if name in self.gone:
            return None
        if name in self.newer:
            return git("cat-file", "blob", f"{REF}:{name}")
        path = (REPO / name).resolve()
        if REPO not in path.parents or not path.is_file():
            return None
        try:
            return path.read_bytes()
        except OSError:
            return None

    def names(self):
        local = {str(p.relative_to(REPO)) for top in ("previews", "results")
                 for p in (REPO / top).rglob("*") if p.is_file()}
        return sorted((local | self.newer) - self.gone)


def payload():
    repo = Repo()

    def text(name):
        raw = repo.read(name)
        return clean(raw.decode("utf-8", "replace")) if raw is not None else None

    names = repo.names()
    data = {key: text(name) for key, name in TEXT.items()}
    data["config"] = json.loads((SITE / "config.json").read_text())
    data["images"] = [n for n in names if IMAGE.match(n)]
    step2 = [n for n in names if STEP2_NOTES.match(n)]
    data["step2"] = text(step2[0]) if step2 else None
    try:
        scores = json.loads(repo.read("results/step-01/scores.json") or b"{}")["scores"]
        data["scores"] = {k: v.get("auc") for k, v in scores.items()}
    except (ValueError, KeyError, AttributeError):
        data["scores"] = {}
    return data


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        host = (self.headers.get("Host") or "").rsplit(":", 1)[0]
        if host not in ("localhost", "127.0.0.1"):
            return self.reply(403, b"This site is for this computer only.", "text/plain")
        path = unquote(urlsplit(self.path).path)
        if path in STATIC:
            name, kind = STATIC[path]
            return self.reply(200, (SITE / name).read_bytes(), kind)
        if path == "/api/data":
            fetch_soon()
            return self.reply(200, json.dumps(payload()).encode(), "application/json")
        if path.startswith("/img/"):
            name = path[5:]
            if IMAGE.match(name) and ".." not in name:
                body = Repo().read(name)
                if body:
                    return self.reply(200, body, "image/png")
        self.reply(404, b"Not found", "text/plain")

    def reply(self, code, body, kind):
        tag = '"' + hashlib.sha1(body).hexdigest() + '"'
        same = code == 200 and self.headers.get("If-None-Match") == tag
        self.send_response(304 if same else code)
        self.send_header("ETag", tag)
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Content-Security-Policy",
                         "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                         "img-src 'self' data:; connect-src 'self'; base-uri 'none'; frame-ancestors 'none'")
        if not same:
            self.send_header("Content-Type", kind)
            self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        if not same:
            try:
                self.wfile.write(body)
            except (BrokenPipeError, ConnectionResetError):
                pass

    def log_message(self, *args):
        pass


class Server(ThreadingHTTPServer):
    daemon_threads = True


if __name__ == "__main__":
    try:
        server = Server(("127.0.0.1", PORT), Handler)
    except OSError:
        sys.exit(f"Port {PORT} is busy. The site is probably already running: http://localhost:{PORT}")
    print(f"Open http://localhost:{PORT}   (press Control-C to stop)", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print()
