"""A/B main.flat_bfs against a bidirectional variant on every maze given.

Every maze is solved by main.flat_bfs, flat_bfs2 below and tools/brute.py; any
mismatch is printed. Then each variant is timed (best of 5) over the files.
usage: python3.13 tools/ab_flat.py <file.in> [...]

Result (pass 2 experiment, kept out of main.py): 0 mismatches on 1,001
mazes. Alone, flat_bfs2 is 2-4x faster on braided/rooms/pockets but 3-12%
slower on full-sweep corridors. Inside the solver it only runs after the
corridor switch, and in-image CPU net of null over 8 hidden-shaped cases
summed 210.8 ms against pass 1's 208.3 ms (serpentine 86.4 vs 79.9), so it
was not adopted. Pass 3 replaced main.flat_bfs with a list-based BFS that
crosses straight corridors in one hop; this script now compares that one.
"""
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.dirname(__file__))
import brute  # noqa: E402
import main as m  # noqa: E402


def flat(blk, w, s, e):
    """main.flat_bfs (pass 3 takes the open-cell bit mask as well)."""
    return m.flat_bfs(blk, w, s, e, int(blk.translate(m._BITS), 2))


def flat_bfs2(block, w, s, e):
    """Bidirectional layered flat BFS with one reach array per side.

    ga[i] / gb[i] is 1 while open cell i is unreached by that side; the
    meeting test runs once per newly reached cell. Expands the smaller
    frontier. A layer reaching a cell the other side reached ends the search
    at ds + de: the balls were disjoint before it, so no path is shorter.
    """
    ga = bytearray(w) + block.translate(m._FLAGS) + bytearray(w)
    gb = bytearray(ga)
    s += w
    e += w
    ga[s] = 0
    gb[e] = 0
    fa, fb = [s], [e]
    d = 0
    while fa:
        d += 1
        nxt = []
        push = nxt.append
        for p in fa:
            for q in (p - 1, p + 1, p - w, p + w):
                if ga[q]:
                    if not gb[q]:
                        return d
                    ga[q] = 0
                    push(q)
        if len(nxt) > len(fb):
            fa, fb, ga, gb = fb, nxt, gb, ga
        else:
            fa = nxt
    return -1


def blocks(data):
    end = data.index(b"\n")
    p = end + 1
    out = []
    for _ in range(int(data[:end])):
        q = data.index(b"\n", p)
        r, c = data[p:q].split()
        w = int(c) + 1
        p = q + 1
        q = p + int(r) * w
        blk = data[p:q]
        out.append((blk, w, blk.find(b"S"), blk.find(b"E")))
        p = q
    return out


def best(fn, mazes):
    t_best = 1e9
    for _ in range(5):
        t = time.perf_counter()
        for blk, w, s, e in mazes:
            fn(blk, w, s, e)
        t_best = min(t_best, time.perf_counter() - t)
    return t_best


bad = 0
total = 0
for path in sys.argv[1:]:
    data = open(path, "rb").read()
    mazes = blocks(data)
    want = brute.answers(data.decode())
    for i, (blk, w, s, e) in enumerate(mazes):
        a, b = flat(blk, w, s, e), flat_bfs2(blk, w, s, e)
        total += 1
        if a != want[i] or b != want[i]:
            bad += 1
            print(f"MISMATCH {path}#{i}: brute={want[i]} flat={a} flat2={b}")
    t1, t2 = best(flat, mazes), best(flat_bfs2, mazes)
    print(f"{os.path.basename(path):24s} flat={t1 * 1000:7.2f} ms  flat2={t2 * 1000:7.2f} ms  ratio={t2 / t1:5.2f}")
print(f"{total} mazes, {bad} mismatches")
sys.exit(1 if bad else 0)
