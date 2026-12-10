"""Exact-string tests for main.py (whole output text compared, not .split()).

usage: python3.13 tools/test_main.py
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import main  # noqa: E402

BRIEF = b"2\n4 5\nS.#..\n..#..\n.#..E\n.....\n3 3\nS#E\n###\n...\n"

CASES = [
    ("brief example", BRIEF, "8\n-1\n"),
    ("brief, no final LF", BRIEF[:-1], "8\n-1\n"),
    ("brief, CRLF", BRIEF.replace(b"\n", b"\r\n"), "8\n-1\n"),
    ("adjacent S E", b"1\n2 2\nSE\n..\n", "1\n"),
    ("diagonal only", b"1\n2 2\nS#\n#E\n", "-1\n"),
    ("no wrap at row end", b"1\n2 3\n..S\nE..\n", "3\n"),
    ("missing S", b"1\n2 2\n..\n.E\n", "-1\n"),
    ("missing E", b"1\n2 2\nS.\n..\n", "-1\n"),
    ("missing both", b"1\n2 2\n..\n..\n", "-1\n"),
    ("1x1 with S only", b"1\n1 1\nS\n", "-1\n"),
    ("1x1 open", b"1\n1 1\n.\n", "-1\n"),
    ("missing S then normal", b"2\n2 2\n..\n.E\n2 2\nS.\n.E\n", "-1\n2\n"),
    ("t=0 with LF", b"0\n", ""),
    ("t=0 bare", b"0", ""),
    ("empty input", b"", ""),
    ("whitespace only", b"\n", ""),
    ("2x120 corridor", b"1\n2 120\nS" + b"." * 118 + b"E\n" + b"#" * 120 + b"\n", "119\n"),
]


def test_cases():
    failed = 0
    for name, data, want in CASES:
        got = main.run(data)
        if got != want:
            failed += 1
            print(f"FAIL {name}: got {got!r}, want {want!r}")
    return failed


def test_files():
    """/input selection: sorted .in files; else non-hidden regular files."""
    failed = 0
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = os.path.join(tmp, "in"), os.path.join(tmp, "out")
        os.makedirs(os.path.join(src, "sub.in"))  # a directory, must be skipped
        os.makedirs(dst)
        open(os.path.join(src, "b.in"), "wb").write(b"1\n2 2\nSE\n..\n")
        open(os.path.join(src, "a.in"), "wb").write(BRIEF)
        open(os.path.join(src, "notes.txt"), "wb").write(b"0\n")
        if main.input_files(src) != ["a.in", "b.in"]:
            failed += 1
            print(f"FAIL input_files: {main.input_files(src)}")
        main.main(src, dst)
        got = {n: open(os.path.join(dst, n)).read() for n in sorted(os.listdir(dst))}
        if got != {"a.out": "8\n-1\n", "b.out": "1\n"}:
            failed += 1
            print(f"FAIL outputs: {got}")
        for n in ("a.in", "b.in"):
            os.remove(os.path.join(src, n))
        open(os.path.join(src, ".hidden"), "wb").write(b"0\n")
        open(os.path.join(src, "case1"), "wb").write(b"1\n2 2\nS.\n.E\n")
        if main.input_files(src) != ["case1", "notes.txt"]:
            failed += 1
            print(f"FAIL fallback: {main.input_files(src)}")
        if main.input_files(os.path.join(tmp, "missing")) != []:
            failed += 1
            print("FAIL missing dir")
    return failed


if __name__ == "__main__":
    bad = test_cases() + test_files()
    print(f"{len(CASES)} cases + file selection: {'all pass' if not bad else f'{bad} failed'}")
    sys.exit(1 if bad else 0)
