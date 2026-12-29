"""Exercise the launcher against disposable services, never the reviewer's state."""
import hashlib
from http.client import HTTPConnection
import os
from pathlib import Path
import re
import select
import shutil
import signal
import socket
import subprocess
import sys
import tempfile
import unittest

LAUNCHER = Path(__file__).resolve().parents[1] / "kit" / "launch.py"
APPS = ("checks", "workroom", "decisions", "desk", "tear_sheet")
SERVICE = """
from http.server import BaseHTTPRequestHandler, HTTPServer
import os, sys, subprocess
from pathlib import Path
assert sys.argv[-2:] == ["--port", "0"]
assert "NODE_OPTIONS" not in os.environ
if "--state" in sys.argv:
    state = Path(sys.argv[sys.argv.index("--state")+1])
    state.mkdir(exist_ok=True)
    with (state / "boots").open("a") as file:
        print(os.getpid(), file=file)
class App(BaseHTTPRequestHandler):
    def log_message(self, *_): pass
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"ready")
with HTTPServer(("127.0.0.1",0), App) as app:
    if sys.argv[1] == "serve":
        # A grandchild inherits a listening socket and ignores TERM.
        import socket
        with socket.socket() as listener:
            listener.bind(("127.0.0.1",0))
            listener.listen()
            subprocess.Popen([sys.executable, "-I", "-S", "-c",
                "import signal,time; signal.signal(signal.SIGTERM,signal.SIG_IGN); time.sleep(60)"],
                pass_fds=(listener.fileno(),))
            Path("../../LocalData/probe").write_text(str(listener.getsockname()[1]))
    print(f"http://127.0.0.1:{app.server_port}/",flush=True)
    app.serve_forever()
"""


def manifest(root):
    (root / "SHA256SUMS").write_text("".join(
        f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(root).as_posix()}\n"
        for p in sorted(root.rglob("*")) if p.is_file() and p.name != ".DS_Store" and p != root / "SHA256SUMS"
        and root / "LocalData" not in p.parents))


def fetch(port, path="/", host=None, check_html=False):
    http = HTTPConnection("127.0.0.1", port, timeout=3)
    try:
        http.request("GET", path, headers={"Host": host} if host else {})
        result = http.getresponse()
        if check_html:
            assert result.getheader("Content-Type") == "text/html; charset=utf-8", result.getheaders()
            assert not result.getheader("Content-Disposition")
        return result.status, result.read()
    finally:
        http.close()


class Launcher(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(prefix="kit smoke ")
        self.addCleanup(folder.cleanup)
        self.root = root = Path(folder.name)
        self.command = [sys.executable, "-I", "-S", "-B", root / "launch.py", "--no-browser"]
        shutil.copyfile(LAUNCHER, root / "launch.py")
        for name in APPS:
            path = root / "apps" / name
            path.mkdir(parents=True)
            (path / ("review.py" if name == "desk" else "serve.py")).write_text(SERVICE)
        (root / "apps/desk/.sources").mkdir()
        (root / "apps/desk/.sources/pin").write_bytes(b"identity")
        self.page = "".join(f'<a href="#run-{name}">{name}</a>' for name in APPS)
        self.page += '<a href="guides/A%20B.html">#run-desk</a>'
        (root / "START_HERE.html").write_text(self.page)
        for directory in ("guides", "sources", "evidence"):
            (root / directory).mkdir()
            (root / directory / "A B.html").write_text(directory)
        marker = '<body data-mode="disk"><a href="#run-desk">Desk</a></body>'
        for directory in ("guides", "evidence"):
            (root / directory / "index.html").write_text(marker)
        manifest(root)
        (root / ".DS_Store").write_bytes(b"metadata")

    def run_once(self, *flags, timeout=8):
        return subprocess.run([*self.command, *flags], capture_output=True, text=True, timeout=timeout)

    def launch(self):
        child = subprocess.Popen(self.command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                 env=dict(os.environ, NODE_OPTIONS="invalid"))
        def cleanup():
            if child.poll() is None:
                child.terminate()
            child.communicate(timeout=5)
        self.addCleanup(cleanup)
        self.assertTrue(select.select([child.stdout], [], [], 8)[0])
        line = child.stdout.readline().decode()
        self.assertRegex(line, r"^http://127\.0\.0\.1:\d+/$")
        port = int(line.split(":")[-1][:-2])
        status, page = fetch(port, check_html=True)
        self.assertEqual(status, 200)
        self.assertEqual(fetch(port, "/START_HERE.html", check_html=True), (200, page))
        ports = [int(p) for p in re.findall(rb'href="http://127\.0\.0\.1:(\d+)/"', page)]
        self.assertEqual(len(set(ports)), 5)
        expected = self.page
        for name, number in zip(APPS, ports, strict=True):
            self.assertEqual(fetch(number), (200, b"ready"))
            expected = expected.replace(f'href="#run-{name}"', f'href="http://127.0.0.1:{number}/"')
        self.assertEqual(page.decode(), expected)
        original = (self.root / "guides/index.html").read_bytes()
        rendered = original.replace(b'data-mode="disk"', b'data-mode="running"').replace(
            b'href="#run-desk"', f'href="http://127.0.0.1:{ports[APPS.index("desk")]}/"'.encode())
        self.assertEqual(fetch(port, "/guides/index.html"), (200, rendered))
        self.assertEqual(fetch(port, "/evidence/index.html"), (200, original))
        return child, [port, *ports, int((self.root / "LocalData/probe").read_text())]

    def assert_stopped(self, child, ports, status=0):
        _, errors = child.communicate(timeout=6)
        self.assertEqual(child.returncode, status, errors)
        for port in ports:
            with socket.socket() as check:
                check.settimeout(1)
                self.assertNotEqual(check.connect_ex(("127.0.0.1", port)), 0)

    def test_lifecycle(self):
        result = self.run_once("--verify-only")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / "LocalData").exists())
        child, ports = self.launch()
        port = ports[0]
        self.assertIn("Already running", self.run_once().stderr)
        for directory in ("guides", "sources", "evidence"):
            self.assertEqual(fetch(port, f"/{directory}/A%20B.html"), (200, directory.encode()))
        for path in ("/LocalData/probe", "/apps/desk/.sources/pin", "/launch.py", "/guides/",
                     "/guides/%2e%2e/launch.py", "/.DS_Store", "/SHA256SUMS"):
            self.assertEqual(fetch(port, path)[0], 404)
        self.assertEqual(fetch(port, host="elsewhere.invalid")[0], 404)
        child.send_signal(signal.SIGINT)
        self.assert_stopped(child, ports)
        child, ports = self.launch()
        for name in ("workroom", "checks"):
            self.assertEqual(len((self.root / "LocalData" / name / "boots").read_text().splitlines()), 2)
        child.terminate()
        self.assert_stopped(child, ports)

    def test_failed_child_stops_others(self):
        child, ports = self.launch()
        os.kill(int((self.root / "LocalData/checks/boots").read_text()), signal.SIGTERM)
        self.assert_stopped(child, ports, 1)

    def test_manifest_and_links(self):
        root = self.root
        pin = root / "apps/desk/.sources/pin"
        pin.write_bytes(b"changed")
        self.assertIn("Changed file", self.run_once().stderr)
        pin.unlink()
        self.assertIn("Missing or extra", self.run_once().stderr)
        pin.symlink_to(root / "launch.py")
        self.assertIn("Linked or special", self.run_once().stderr)
        pin.unlink()
        pin.write_bytes(b"identity")
        (root / "LocalData/workroom").symlink_to(root / "guides")
        self.assertIn("Linked or special", self.run_once().stderr)
        (root / "LocalData/workroom").unlink()
        with (root / "SHA256SUMS").open("a") as file:
            file.write((root / "SHA256SUMS").read_text().splitlines()[0] + "\n")
        self.assertIn("Invalid or repeated", self.run_once().stderr)
        (root / "START_HERE.html").write_text(self.page.replace("#run-checks", "#typo"))
        manifest(root)
        self.assertIn("Missing checks link", self.run_once().stderr)
        self.assertFalse((root / "LocalData/probe").exists())

    def test_startup_timeout(self):
        (self.root / "apps/workroom/serve.py").write_text("import time; time.sleep(60)")
        manifest(self.root)
        result = self.run_once(timeout=35)
        self.assertIn("Timed out starting workroom", result.stderr)
        self.assert_stopped_listener()

    def assert_stopped_listener(self):
        with socket.socket() as check:
            check.settimeout(1)
            port = int((self.root / "LocalData/probe").read_text())
            self.assertNotEqual(check.connect_ex(("127.0.0.1", port)), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
