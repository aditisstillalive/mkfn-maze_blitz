"""Cross-check main.run against tools/brute.py and time it.

usage: python3.13 tools/check.py <file.in> [...]   (one line per file)
Each file: answers must match brute force (and examples/reference .out when
given with --ref DIR); prints solve time in ms, best of 5.
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import brute  # noqa: E402
import main as entry  # noqa: E402


def check(path, ref_dir=None):
    data = open(path, "rb").read()
    got = entry.run(data).split()
    want = [str(a) for a in brute.answers(data.decode())]
    ref_path = os.path.join(ref_dir or "", os.path.basename(path)[:-3] + ".out")
    if ref_dir and os.path.exists(ref_path):
        ref = open(ref_path).read().split()
        assert ref == want, f"{path}: brute disagrees with reference"
    bad = [i for i, (g, w) in enumerate(zip(got, want)) if g != w]
    if len(got) != len(want) or bad:
        print(f"FAIL {path}: {len(got)} vs {len(want)} answers, mismatches at {bad[:10]}")
        return False
    best = min(_time(entry.run, data) for _ in range(5))
    cells = sum(int(a) * int(b) for a, b in (l.split() for l in _headers(data)))
    print(f"ok   {os.path.basename(path):28s} mazes={len(got):3d} cells={cells:7d} max={max(map(int, got)):5d} solve={best * 1000:7.2f} ms")
    return True


def _headers(data):
    lines = data.decode().split("\n")
    i, out = 1, []
    for _ in range(int(lines[0])):
        out.append(lines[i])
        i += 1 + int(lines[i].split()[0])
    return out


def _time(fn, arg):
    t = time.perf_counter()
    fn(arg)
    return time.perf_counter() - t


if __name__ == "__main__":
    args = sys.argv[1:]
    ref = None
    if "--ref" in args:
        i = args.index("--ref")
        ref = args[i + 1]
        del args[i : i + 2]
    ok = all([check(p, ref) for p in args])
    sys.exit(0 if ok else 1)
