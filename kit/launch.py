"""Verify an extracted kit, then run its five local apps until Ctrl+C."""
import argparse
import hashlib
from http.client import HTTPConnection, HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import os
from pathlib import Path
import re
import select
import shutil
import signal
import stat
import subprocess
import sys
import threading
import time
from urllib.parse import unquote
import webbrowser

ROOT = Path(__file__).resolve().parent
STATE = ROOT / "LocalData"
APPS = ("workroom", "decisions", "tear_sheet", "checks", "desk")
STATIC = ("evidence/", "guides/", "sources/")
HOST = "127.0.0.1"
MIME = {
    ".html": "text/html; charset=utf-8", ".css": "text/css; charset=utf-8",
    ".md": "text/plain; charset=utf-8", ".txt": "text/plain; charset=utf-8",
    ".json": "application/json", ".csv": "text/csv; charset=utf-8",
    ".pdf": "application/pdf", ".zip": "application/zip",
    ".docx": "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    ".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
    ".webp": "image/webp", ".gif": "image/gif", ".mp4": "video/mp4",
}
STOP = False


def files(folder):
    for path in folder.iterdir():
        info = path.lstat()
        if stat.S_ISDIR(info.st_mode):
            yield from files(path)
        elif stat.S_ISREG(info.st_mode) and info.st_nlink == 1:
            yield path
        else:
            raise ValueError(f"Linked or special file: {path.relative_to(ROOT)}")


def verify():
    # Compare paths to the real inventory before opening any manifest entry.
    if Path(__file__).is_symlink():
        raise ValueError("Run launch.py directly from its extracted folder.")
    actual = {}
    for path in files(ROOT):
        if STATE not in path.parents and path.name != ".DS_Store":
            actual[path.relative_to(ROOT).as_posix()] = path
    if "SHA256SUMS" not in actual:
        raise ValueError("Missing SHA256SUMS. Extract the complete ZIP.")
    expected = {}
    for row in actual.pop("SHA256SUMS").read_text("utf-8").splitlines():
        digest, _, key = row.partition("  ")
        if (not re.fullmatch("[a-f0-9]{64}", digest) or not key
                or "\\" in key or key in expected):
            raise ValueError("Invalid or repeated SHA256SUMS entry.")
        expected[key] = digest
    differences = actual.keys() ^ expected.keys()
    if differences:
        raise ValueError(f"Missing or extra file: {min(differences)}. Use a fresh extraction.")
    required = {"launch.py", "START_HERE.html", "apps/desk/review.py"}
    required.update(f"apps/{app}/serve.py" for app in APPS if app != "desk")
    if required - expected.keys() or not any(k.startswith("apps/desk/.sources/") for k in actual):
        raise ValueError("Incomplete package. Include all five apps and hidden desk sources.")
    # Keep verified pages in memory. Requests never become filesystem lookups.
    pages = {}
    for key, path in actual.items():
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != expected[key]:
            raise ValueError(f"Changed file: {key}. Use a fresh extraction.")
        if key == "START_HERE.html" or key.startswith(STATIC):
            pages["/" + key] = data
    for app in APPS:
        if f'href="#run-{app}"'.encode() not in pages["/START_HERE.html"]:
            raise ValueError(f"Missing {app} link in START_HERE.html.")
    return pages, len(actual)


class Page(BaseHTTPRequestHandler):
    timeout = 8

    def log_message(self, *args):
        pass

    def do_GET(self):
        path = unquote(self.path.partition("?")[0])
        if (self.headers.get_all("Host") != [f"{HOST}:{self.server.server_port}"]
                or path not in self.server.pages):
            self.send_error(404)
            return
        body = self.server.pages[path]
        extension = ".html" if path == "/" else Path(path).suffix.lower()
        mime = MIME.get(extension, "application/octet-stream")
        self.send_response(200)
        self.send_header("Content-Type", mime)
        self.send_header("Content-Length", str(len(body)))
        if mime == "application/octet-stream":
            self.send_header("Content-Disposition", "attachment")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Security-Policy", "default-src 'none'; base-uri 'none'; "
                         "frame-ancestors 'none'; form-action 'none'; img-src 'self' data:; "
                         "style-src 'self' 'unsafe-inline'; media-src 'self'")
        self.end_headers()
        if self.command == "GET":
            self.wfile.write(body)

    do_HEAD = do_GET


def request_stop(*_):
    global STOP
    STOP = True


def check(children):
    if STOP:
        raise KeyboardInterrupt
    for app, child in children.items():
        if child.poll() is not None:
            raise ValueError(f"{app} stopped. Review the error above and restart launch.py.")


def ready(app, children, deadline):
    stream = children[app].stdout
    line = b""
    while b"\n" not in line and len(line) < 128:
        check(children)
        if time.monotonic() > deadline:
            raise ValueError(f"Timed out starting {app}.")
        if select.select([stream], [], [], 0.15)[0]:
            block = os.read(stream.fileno(), 128)
            if not block:
                raise ValueError(f"{app} failed to start. Review the error above.")
            line += block
    match = re.fullmatch(rb"http://127\.0\.0\.1:([1-9][0-9]{0,4})/", line.partition(b"\n")[0])
    if not match or int(match[1]) > 65535:
        raise ValueError(f"Invalid local address from {app}.")
    connection = HTTPConnection(HOST, int(match[1]), timeout=3)
    try:
        connection.request("GET", "/")
        response = connection.getresponse()
        if response.status != 200 or not response.read(1):
            raise ValueError(f"{app} returned no start page.")
    finally:
        connection.close()
    return match[0]


def stop_all(children):
    # The desk may own additional demo processes even after its leader exits.
    failures = []
    for sig in (signal.SIGTERM, signal.SIGKILL):
        for child in children.values():
            # macOS may report EPERM for a group containing only a zombie.
            child.poll()
            try:
                os.killpg(child.pid, sig)
            except ProcessLookupError:
                pass
            except PermissionError:
                # A leader can exit between poll and killpg. Retry after reaping.
                if sig == signal.SIGKILL:
                    child.poll()
                    try:
                        os.killpg(child.pid, sig)
                    except ProcessLookupError:
                        pass
                    except PermissionError:
                        failures.append(child.pid)
        if sig == signal.SIGTERM:
            time.sleep(0.2)
    for child in children.values():
        try:
            child.wait(timeout=3)
        except subprocess.TimeoutExpired:
            failures.append(child.pid)
        child.stdout.close()
    if failures:
        raise ValueError(f"Could not confirm shutdown of local process groups {failures}.")


def serve(pages, lock, browser):
    # No provider settings, user site packages, NODE_OPTIONS or relative PATH.
    env = {key: os.environ[key] for key in ("TMPDIR", "LANG", "LC_ALL") if key in os.environ}
    env["PATH"] = os.pathsep.join(p for p in os.get_exec_path() if os.path.isabs(p))
    if not shutil.which("node", path=env["PATH"]):
        raise ValueError("Node.js 24 must be on PATH to run the desk.")
    children = {}
    server = ThreadingHTTPServer((HOST, 0), Page)
    try:
        deadline = time.monotonic() + 25
        for app in APPS:
            check(children)
            args = ["review.py", "serve"] if app == "desk" else ["serve.py"]
            if app in ("workroom", "checks"):
                args.extend(["--state", STATE / app])
            if app == "tear_sheet":
                args.extend(["--launcher-port", str(server.server_port)])
            children[app] = subprocess.Popen(
                [sys.executable, "-S", "-E", "-B", *args, "--port", "0"],
                cwd=ROOT / "apps" / app, env=env, start_new_session=True,
                pass_fds=(lock,), stdin=subprocess.DEVNULL, stdout=subprocess.PIPE)
        urls = {app: ready(app, children, deadline) for app in APPS}
        # Only the kit's own reading pages are linked to ephemeral app ports.
        # Leave original files, recorded evidence and source snapshots intact.
        for key, page in list(pages.items()):
            if key != "/START_HERE.html" and not (key.startswith("/guides/") and key.endswith(".html")):
                continue
            page = page.replace(b'data-mode="disk"', b'data-mode="running"')
            for app, url in urls.items():
                page = page.replace(f'href="#run-{app}"'.encode(), b'href="' + url + b'"')
            pages[key] = page
        pages["/"] = pages["/START_HERE.html"]
        server.timeout = 0.3
        server.pages = pages
        check(children)
        url = f"http://{HOST}:{server.server_port}/"
        print(url, flush=True)
        print("Keep this terminal open. Press Ctrl+C to stop all six local servers.", flush=True)
        if browser:
            threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()
        while not STOP:
            check(children)
            server.handle_request()
    finally:
        server.server_close()
        stop_all(children)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--no-browser", action="store_true", help="print the URL without opening it")
    parser.add_argument("--verify-only", action="store_true", help="check files without running any app")
    args = parser.parse_args()
    if args.verify_only:
        _, count = verify()
        print(f"Verified {count} package files and five launch links. No apps started.")
        return
    if os.name != "posix" or sys.version_info[:2] != (3, 12):
        raise ValueError("Run with Python 3.12 on a POSIX system.")
    import fcntl
    os.umask(0o077)
    for sig in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(sig, request_stop)
    if STATE.is_symlink():
        raise ValueError("LocalData cannot be a link.")
    STATE.mkdir(exist_ok=True)
    # An inherited flock also protects state if a parent dies unexpectedly.
    lock = os.open(STATE / ".launch.lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    try:
        if not stat.S_ISREG(os.fstat(lock).st_mode) or os.fstat(lock).st_nlink != 1:
            raise ValueError("Invalid LocalData lock.")
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError("Already running. Stop this kit in the original terminal first.") from None
        pages, _ = verify()
        serve(pages, lock, not args.no_browser)
    finally:
        os.close(lock)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
    except (OSError, ValueError, HTTPException, subprocess.TimeoutExpired) as error:
        sys.exit(f"Could not launch: {error}")
