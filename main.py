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
# cells not yet reached. Searching from S and E alternately ends unreachable
# mazes as soon as the smaller side runs dry (S or E shut in a pocket).
#
# Long corridors (serpentines, perfect mazes) need thousands of layers, and a
# bitset layer costs the whole grid, while a flat-array BFS costs each open
# cell once. Measured on CPython 3.13: a half-layer is ~1.5 us + 0.15 ns/bit,
# a flat BFS ~250 ns per open cell. So the bitset search gets a budget of
# half-layers equal to the flat BFS's whole cost (open*1667 // (10000 + bits));
# past it, the maze is re-solved by flat BFS. Worst case is about twice the
# better method (ski rental); open grids and pockets never reach the budget.
import os

# bytes -> ASCII '0'/'1': open cells to '1', everything else to '0'
_BITS = bytes((49 if c in b".SE" else 48) for c in range(256))
# bytes -> 0/1 cell flags for the flat BFS
_FLAGS = bytes((1 if c in b".SE" else 0) for c in range(256))


def flat_bfs(block, w, s, e):
    """Layered BFS over a flat bytearray padded by a wall row top and bottom.

    s, e are indices into block; the LF column is the side wall pad.
    """
    g = bytearray(w) + block.translate(_FLAGS) + bytearray(w)
    s += w
    e += w
    g[s] = 0
    frontier = [s]
    d = 0
    while frontier:
        d += 1
        nxt = []
        push = nxt.append
        for p in frontier:
            q = p - 1
            if g[q]:
                g[q] = 0
                push(q)
            q = p + 1
            if g[q]:
                g[q] = 0
                push(q)
            q = p - w
            if g[q]:
                g[q] = 0
                push(q)
            q = p + w
            if g[q]:
                g[q] = 0
                push(q)
        if not g[e]:
            return d
        frontier = nxt
    return -1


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
    fs = 1 << (n - si)
    fe = 1 << (n - ei)
    layer_cost = 10000 + n  # one half-layer, in units of 0.15 ns
    budget = opn.bit_count() * 1667 // layer_cost
    rs = opn ^ fs  # open cells S has not reached
    re_ = opn ^ fe  # open cells E has not reached
    vs = fs  # cells S has reached
    ve = fe  # cells E has reached
    d = 0
    check = 16
    while True:
        if d >= check:
            # Corridor frontiers: the last two half-layers reached under a
            # quarter of the cells a flat BFS processes in the time of two
            # bitset half-layers. The factor 4 keeps rooms and dense random
            # mazes, whose thin stretches end soon, on the bitset.
            if d > budget or (fs.bit_count() + fe.bit_count()) * 6668 < 2 * layer_cost:
                return flat_bfs(block, w, si, ei)
            check += 32
        d += 1
        fs = ((fs << 1) | (fs >> 1) | (fs << w) | (fs >> w)) & rs
        if not fs:
            return -1
        if fs & ve:
            return d
        rs ^= fs
        vs |= fs
        d += 1
        fe = ((fe << 1) | (fe >> 1) | (fe << w) | (fe >> w)) & re_
        if not fe:
            return -1
        if fe & vs:
            return d
        re_ ^= fe
        ve |= fe


def run(data):
    """Answers for a whole input file, as the output text ('' for no mazes)."""
    if b"\r" in data:
        data = data.replace(b"\r\n", b"\n")
    if not data.strip():
        return ""
    if not data.endswith(b"\n"):
        data += b"\n"
    lines_end = data.index(b"\n")
    t = int(data[:lines_end])
    if t <= 0:
        return ""
    p = lines_end + 1
    out = []
    for _ in range(t):
        q = data.index(b"\n", p)
        r, c = data[p:q].split()
        w = int(c) + 1
        p = q + 1
        q = p + int(r) * w
        out.append(str(solve(data[p:q], w)))
        p = q
    return "\n".join(out) + "\n"


def input_files(root="/input"):
    """Sorted regular .in files in root; failing that, regular non-hidden files."""
    try:
        with os.scandir(root) as it:
            files = sorted(e.name for e in it if e.is_file())
    except OSError:
        return []
    ins = [n for n in files if n.endswith(".in")]
    return ins or [n for n in files if not n.startswith(".")]


def main(root="/input", out_root="/output"):
    names = input_files(root)
    for name in names:
        with open(root + "/" + name, "rb") as f:
            data = f.read()
        stem = name[:-3] if name.endswith(".in") else name
        with open(out_root + "/" + stem + ".out", "w") as f:
            f.write(run(data))
    if not names:  # the listing's sample check pipes stdin to stdout
        import sys

        sys.stdout.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
