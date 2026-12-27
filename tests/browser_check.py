"""Fresh offline browser journey, using the actual unchanged public launcher."""
import hashlib
import json
from pathlib import Path
import subprocess
import select
import sys
import tempfile
import time
from urllib.request import urlopen
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
URL = "http://127.0.0.1:42861/"
NOTE = "Verify payment date & keep receipt."
NS = {"w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main"}
SOURCE = "44b8b7995569ee5ebfc0302fdec5dc821f4fde59d9648dadca1ed2f944c8c2bc"


def downloaded(page, selector, target):
    with page.expect_download() as receipt:
        page.locator(selector).click()
    download = receipt.value
    download.save_as(target)
    assert download.failure() is None
    return download.suggested_filename


def check_pair(docx, json_path, revision, overdue, note, title, status, names):
    record = json.loads(json_path.read_text())
    # The expected business outcome is fixed independently of the generated file.
    assert record["format"] == "kpb.web-a/1"
    assert record["case"] == "corrected"
    assert record["revision"] == revision
    assert record["source_sha256"] == SOURCE
    assert record["inputs"] == {"outstanding_idr": 500000, "overdue_idr": overdue}
    assert record["note"] == note
    assert record["decision"]["title"] == title
    assert record["decision"]["status"] == status
    assert record["issuer_approval"] == "Unknown"
    assert record["scope"] == "Synthetic preparation exercise. Approval permits local download only."
    digest = record.pop("approved_sha256")
    # This public format hashes insertion-ordered compact JSON; these fixtures are ASCII.
    compact = json.dumps(record, separators=(",", ":"), ensure_ascii=False).encode()
    assert hashlib.sha256(compact).hexdigest() == digest
    assert names == [f"KPB-corrected-r{revision}-{digest[:10]}.{ext}" for ext in ("docx", "json")]
    with ZipFile(docx) as zipped:
        assert zipped.testzip() is None
        assert set(zipped.namelist()) == {"[Content_Types].xml", "_rels/.rels", "word/document.xml"}
        xml = ET.fromstring(zipped.read("word/document.xml"))
        paragraphs = ["".join(p.itertext()) for p in xml.findall(".//w:p/w:r/w:t", NS)]
    expected = [
        f"KPB   /   APPLICATION PREPARATION     •     Corrected   /   Revision {revision}",
        title, record["decision"]["reason"], "STATEMENT",
        "Outstanding     Rp500,000", f"Overdue             Rp{overdue:,}",
        "HANDOFF NOTE", note or "No note added.", "LOCAL APPROVAL",
        record["scope"] + " Issuer approval remains unknown.",
        f'{status}   /   {record["selection"]}',
        "Approved SHA-256   " + digest, "Source SHA-256   " + SOURCE,
    ]
    assert paragraphs == expected, paragraphs
    return digest


def locked(page):
    for selector in ("#approve", "#wordNow", "#jsonNow", "#docx", "#json"):
        expect(page.locator(selector)).to_be_disabled()
    assert page.evaluate("localStorage.getItem('kpb.web-a.book.1.download')") is None


def run_browser(directory):
    with sync_playwright() as pw:
        # Deliberately require sandbox isolation. Never fall back to --no-sandbox.
        profile = directory / "profile"
        opts = dict(headless=True, chromium_sandbox=True, accept_downloads=True,
                    viewport={"width": 390, "height": 844})
        requests, errors = [], []

        def begin():
            context = pw.chromium.launch_persistent_context(profile, **opts)
            def route(request):
                if not request.request.url.startswith(URL):
                    requests.append(request.request.url)
                    request.abort()
                else:
                    request.continue_()
            context.route("**/*", route)
            page = context.pages[0]
            page.on("pageerror", lambda error: errors.append(str(error)))
            page.goto(URL)
            return context, page

        def pair(page, revision, first_selector, overdue, note, title, status):
            doc = directory / f"r{revision}.docx"
            data = directory / f"r{revision}.json"
            names = [downloaded(page, first_selector, doc), downloaded(page, "#json", data)]
            digest = check_pair(doc, data, revision, overdue, note, title, status, names)
            expect(page.locator("#fingerprint")).to_have_text(digest)
            return digest, doc.read_bytes(), data.read_bytes()

        context, page = begin()
        try:
            expect(page.locator("#verdict")).to_have_text("Reconcile the figures")
            expect(page.locator("#wordNow")).to_be_enabled()
            page.locator("#corrected").click()
            expect(page.locator("#verdict")).to_have_text("Prepare the request")
            expect(page.locator("#wordNow")).to_be_enabled()
            first = pair(page, 1, "#wordNow", 0, "", "Prepare the request", "PROCEED_WITH_ACTIONS")
            page.locator("#note").fill(NOTE)
            page.locator("#overdue").fill("25000")
            expect(page.locator("#edition")).to_have_text("Corrected · Revision 2")
            expect(page.locator("#verdict")).to_have_text("Wait before preparing")
            expect(page.locator("#docx")).to_be_disabled()
            expect(page.locator("#json")).to_be_disabled()
            expect(page.locator("#wordNow")).to_be_enabled()
            assert page.evaluate("localStorage.getItem('kpb.web-a.book.1.download')") is None
            second = pair(page, 2, "#wordNow", 25000, NOTE, "Wait before preparing", "WAIT_IMPROVE")
            assert first[0] != second[0]
        finally:
            context.close()

        # Cold restart in the same isolated profile must grant the same bytes.
        context, page = begin()
        try:
            expect(page.locator("#approval")).to_have_text("Approved")
            after = pair(page, 2, "#docx", 25000, NOTE, "Wait before preparing", "WAIT_IMPROVE")
            assert after == second

            page.locator("#revoke").click()
            expect(page.locator("#approval")).to_have_text("Awaiting approval")
            expect(page.locator("#docx")).to_be_disabled()
            expect(page.locator("#json")).to_be_disabled()
            assert page.evaluate("localStorage.getItem('kpb.web-a.book.1.download')") is None

            # A blank amount is an invalid draft, not a new approved review.
            page.locator("#overdue").fill("")
            expect(page.locator("#verdict")).to_have_text("Check the input")
            locked(page)
            observed_downloads = []
            page.on("download", lambda item: observed_downloads.append(item.suggested_filename))
            for selector in ("#wordNow", "#jsonNow", "#docx", "#json"):
                page.locator(selector).dispatch_event("click")
            page.wait_for_timeout(200)
            assert observed_downloads == [], observed_downloads
            assert requests == [], requests
            assert errors == [], errors
        finally:
            context.close()
    print("PASS: Corrected r1, revised r2, exact Word/JSON digest, restart, revocation and invalid-input hold.")


def main():
    with tempfile.TemporaryDirectory(prefix="front-door-ci-") as tmp:
        directory = Path(tmp)
        with subprocess.Popen([sys.executable, "-IB", str(ROOT / "Open_local.py"), "--no-browser"],
                              cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as server:
            try:
                if not select.select([server.stdout], [], [], 10)[0]:
                    raise RuntimeError("Local launcher produced no readiness line.")
                if not server.stdout.readline().startswith(URL + " "):
                    raise RuntimeError("Local launcher did not start on the expected port.")
                for _ in range(100):
                    if server.poll() is not None:
                        raise RuntimeError("Local launcher exited before readiness: " + server.stderr.read())
                    try:
                        with urlopen(URL, timeout=0.2) as response:
                            assert response.read() == (ROOT / "Start.html").read_bytes()
                        break
                    except OSError:
                        time.sleep(0.1)
                else:
                    raise RuntimeError("Local launcher did not become ready.")
                run_browser(directory)
            finally:
                if server.poll() is None:
                    server.terminate()
                    try:
                        server.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        server.kill()


if __name__ == "__main__":
    main()
