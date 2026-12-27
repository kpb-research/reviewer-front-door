"""Verify exact tracked input inventory; no product source changes permitted."""
from pathlib import Path
import ast
import hashlib
import subprocess

ROOT = Path(__file__).resolve().parents[1]


def manifest(name):
    rows = (ROOT / name).read_text().splitlines()
    entries = {}
    for row in rows:
        digest, path = row.split("  ", 1)
        assert path not in entries and len(digest) == 64
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path
        entries[path] = digest
    return set(entries)


def main():
    assert manifest("SHA256SUMS") == {"Start.html", "Open_local.py", "README.md"}
    tracked = set(subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
                  .decode().strip("\0").split("\0"))
    assert manifest("CI_SHA256SUMS") == tracked - {"CI_SHA256SUMS"}
    for path in ("Open_local.py", "tests/static_check.py", "tests/browser_check.py"):
        ast.parse((ROOT / path).read_text(), filename=path)
    print("Original and CI inventory checks passed; Python sources parse.")


if __name__ == "__main__":
    main()
