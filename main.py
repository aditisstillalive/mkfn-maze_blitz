# 64-Maze Blitz — make.fun entry: exact BFS shortest paths for a batch of mazes.
#
# Answers every regular .in file in /input, in sorted order (none: every
# regular non-hidden file; still none: stdin to stdout), each to
# /output/<stem>.out: one line per maze, the fewest up/down/left/right steps
# from S to E, or -1 (also -1 if a maze lacks S or E; 0 if they coincide).
#
# Bitset BFS on Python big ints. A maze block of R lines of C chars plus their
# LF is read as one bit string of width W = C + 1: open cells (. S E) are 1,
# walls and the LF column are 0. The LF column is the wall pad that stops a
# left/right step wrapping into the next row; steps off the top or bottom fall
# outside the open mask. One BFS layer is four shifts, ORed, masked by the
# cells not yet reached. S and E expand alternately (the loop swaps sides), so
# a maze with S or E shut in a pocket ends as soon as that side runs dry.
#
# Corridors need thousands of layers, and a bitset layer costs the whole grid,
# while a flat BFS costs each cell it reaches once. Measured on CPython 3.13: a
# half-layer is ~1.5 us + 0.15 ns/bit, a flat BFS ~250 ns per cell. Checked at
# half-layer 8 and every 16 after, a frontier under 1/3 of what a flat BFS
# clears in the time of two half-layers, twice in a row (rooms and dense mazes
# are thin only at a door), or a spent budget of half-layers equal to a flat
# BFS's whole cost, hands the maze to flat_bfs, which solves it from scratch.
#
# flat_bfs walks a list of 0/1 cell flags padded by a wall row top and bottom.
# Where straight one-cell-wide corridors at least 2 cells long (open on one
# axis, walled on the other, S and E excluded) hold at least a quarter of the
# open cells, entering one
# walks it to its far end in a tight loop and queues that end at its true
# distance (pend), instead of one BFS layer per cell. Only a corridor's two end
# cells are marked: its inner cells can be entered through them alone.
#
# Compiling this file is part of every run's CPU time (~1.4 ms), so the code
# is kept short: every statement costs about 7 us of compile on each test.
import os

# bytes -> ASCII '0'/'1': open cells to '1', everything else to '0'
_BITS = bytes((49 if c in b".SE" else 48) for c in range(256))
# ASCII '0'/'1' -> bytes 0/1, and bytes -> 0/1 open-cell flags
_DIGITS = bytes.maketrans(b"01", b"\0\1")
_FLAGS = _BITS.translate(_DIGITS)


def hop(g, R, pend, p, q, d):
    """From p at distance d, cross the corridor that starts at q."""
    k = q - p
    j = q + k
    while R[j]:
        j += k
    g[q] = g[j - k] = 0  # j is the open cell past the corridor's far end
    if g[j]:
        d += (j - p) // k
        if d in pend:
            pend[d].append(j)
        else:
            pend[d] = [j]


def flat_bfs(block, w, s, e, opn):
    """Layered BFS from S over the cell flags, crossing corridors by hop()."""
    n = len(block) - 1
    wl = ((1 << (n + 1)) - 1) ^ opn
    se = ~((1 << (n - s)) | (1 << (n - e)))
    h = opn & se & (opn << 1) & (opn >> 1) & (wl << w) & (wl >> w)
    v = opn & se & (opn << w) & (opn >> w) & (wl << 1) & (wl >> 1)
    h &= h >> 1  # corridors of 2+ cells: a 1-cell gap is cheaper as a step
    v &= v >> w
    run = h | (h << 1) | v | (v << w)
    if run.bit_count() * 4 < opn.bit_count():
        run = 0
    pad = bytes(w)
    R = pad + format(run, "0%db" % (n + 1)).encode().translate(_DIGITS) + pad
    g = [0] * w + list(block.translate(_FLAGS)) + [0] * w
    pend = {}  # distance -> corridor far ends arriving then
    s += w
    e += w
    g[s] = 0
    frontier = [s]
    d = 0
    while True:
        nxt = []
        push = nxt.append
        for p in frontier:
            q = p - 1
            if g[q]:
                if R[q]:
                    hop(g, R, pend, p, q, d)
                else:
                    g[q] = 0
                    push(q)
            q = p + 1
            if g[q]:
                if R[q]:
                    hop(g, R, pend, p, q, d)
                else:
                    g[q] = 0
                    push(q)
            q = p - w
            if g[q]:
                if R[q]:
                    hop(g, R, pend, p, q, d)
                else:
                    g[q] = 0
                    push(q)
            q = p + w
            if g[q]:
                if R[q]:
                    hop(g, R, pend, p, q, d)
                else:
                    g[q] = 0
                    push(q)
        d += 1
        if not g[e]:
            return d
        for j in pend.pop(d, ()):
            if g[j]:
                if j == e:
                    return d
                g[j] = 0
                push(j)
        if not nxt:
            if not pend:
                return -1
            d = min(pend) - 1  # nothing until the next corridor end arrives
        frontier = nxt


def solve(block, w):
    """Fewest steps S->E in one maze block (rows of width w incl. LF), or -1."""
    n = len(block) - 1
    opn = int(block.translate(_BITS), 2)
    si = block.find(b"S")
    ei = block.find(b"E")
    if si < 0 or ei < 0:  # no S or no E: nothing to reach
        return -1
    if si == ei:
        return 0
    f = 1 << (n - si)  # this side's frontier, then the other side's
    fo = 1 << (n - ei)
    r = opn ^ f  # open cells this side has not reached
    ro = opn ^ fo
    cost = 10000 + n  # one half-layer, in units of 0.15 ns
    budget = opn.bit_count() * 1667 // cost
    d = 0
    check = 8
    hits = 0
    while True:
        if d >= check:
            hits = hits + 1 if (f.bit_count() + fo.bit_count()) * 5000 < 2 * cost else 0
            if hits > 1 or d > budget:
                return flat_bfs(block, w, si, ei, opn)
            check += 16
        d += 1
        f = ((f << 1) | (f >> 1) | (f << w) | (f >> w)) & r
        if not f:
            return -1
        if f & ro != f:  # reached a cell the other side has reached
            return d
        r ^= f
        f, fo, r, ro = fo, f, ro, r


def run(data):
    """Answers for a whole input file, as the output text ('' for no mazes)."""
    if b"\r" in data:
        data = data.replace(b"\r\n", b"\n")
    data += b"\n"  # a missing final LF; a spare one is never read
    p = data.index(b"\n") + 1
    out = []
    for _ in range(int(data[:p].strip() or 0)):
        q = data.index(b"\n", p)
        r, c = data[p:q].split()
        w = int(c) + 1
        p = q + 1 + int(r) * w
        out.append(str(solve(data[q + 1:p], w)))
    return "\n".join(out) + "\n" if out else ""


def input_files(root="/input"):
    """Sorted regular .in files in root; failing that, regular non-hidden files."""
    try:
        names = sorted(e.name for e in os.scandir(root) if e.is_file())
    except OSError:
        return []
    return [n for n in names if n[-3:] == ".in"] or [n for n in names if n[:1] != "."]


def main(root="/input", out_root="/output"):
    names = input_files(root)
    for name in names:
        data = open(root + "/" + name, "rb").read()
        open(out_root + "/" + name.removesuffix(".in") + ".out", "w").write(run(data))
    if not names:  # the listing's sample check pipes stdin to stdout
        import sys

        sys.stdout.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
