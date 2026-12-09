"""Seeded maze generator covering the kinds the rules list for hidden tests.

Kinds: random walls, dense near percolation, rooms with doors, open grids,
S/E shut in a pocket, caves, serpentine and spiral corridors, perfect and
braided mazes, thin 2xN / Nx2 corridors, and tiny edge mazes.
usage: python3 tools/gen.py <seed> <kind|mix> <count> [maxcells] > test.in
"""
import random
import sys


def place_se(g, rng, far=False):
    cells = [(y, x) for y, row in enumerate(g) for x, ch in enumerate(row) if ch == "."]
    if len(cells) < 2:
        g[0][0] = "."
        g[-1][-1] = "."
        cells = [(0, 0), (len(g) - 1, len(g[0]) - 1)]
    if far:
        s, e = cells[0], cells[-1]
    else:
        s, e = rng.sample(cells, 2)
    g[s[0]][s[1]] = "S"
    g[e[0]][e[1]] = "E"
    return g


def random_walls(rng, r, c, p):
    return place_se([["#" if rng.random() < p else "." for _ in range(c)] for _ in range(r)], rng)


def rooms(rng, r, c):
    g = [["." for _ in range(c)] for _ in range(r)]
    step = rng.randint(5, 12)
    for y in range(0, r, step):
        for x in range(c):
            g[y][x] = "#"
    for x in range(0, c, step):
        for y in range(r):
            g[y][x] = "#"
    for y in range(0, r, step):
        for x0 in range(0, c, step):
            if rng.random() < 0.7 and x0 + 1 < c:
                g[y][rng.randint(x0 + 1, min(c - 1, x0 + step - 1))] = "."
    for x in range(0, c, step):
        for y0 in range(0, r, step):
            if rng.random() < 0.7 and y0 + 1 < r:
                g[rng.randint(y0 + 1, min(r - 1, y0 + step - 1))][x] = "."
    return place_se(g, rng)


def pocket(rng, r, c):
    g = [["#" if rng.random() < 0.1 else "." for _ in range(c)] for _ in range(r)]
    py, px = rng.randint(2, r - 3), rng.randint(2, c - 3)
    for y in range(py - 2, py + 3):
        for x in range(px - 2, px + 3):
            g[y][x] = "#" if max(abs(y - py), abs(x - px)) == 2 else "."
    for row in g:
        for x, ch in enumerate(row):
            if ch in "SE":
                row[x] = "."
    inner = (py, px)
    outer = None
    while outer is None:
        y, x = rng.randrange(r), rng.randrange(c)
        if g[y][x] == "." and max(abs(y - py), abs(x - px)) > 2:
            outer = (y, x)
    a, b = (inner, outer) if rng.random() < 0.5 else (outer, inner)
    g[a[0]][a[1]] = "S"
    g[b[0]][b[1]] = "E"
    return g


def cave(rng, r, c):
    g = [["#" if y in (0, r - 1) or x in (0, c - 1) or rng.random() < 0.08 else "." for x in range(c)] for y in range(r)]
    return place_se(g, rng)


def serpentine_any(rng, r, c):
    """Serpentine with S and E anywhere on the corridor, not only at its ends."""
    g = serpentine(rng, r, c)
    for row in g:
        for x, ch in enumerate(row):
            if ch in "SE":
                row[x] = "."
    return place_se(g, rng)


def serpentine(rng, r, c):
    g = [["#" for _ in range(c)] for _ in range(r)]
    for y in range(0, r, 2):
        for x in range(c):
            g[y][x] = "."
        if y + 1 < r:
            g[y + 1][c - 1 if (y // 2) % 2 == 0 else 0] = "."
    return place_se(g, rng, far=True)


def spiral(rng, r, c):
    g = [["#" for _ in range(c)] for _ in range(r)]
    y, x = 0, 0
    top, bot, lef, rig = 0, r - 1, 0, c - 1
    while top <= bot and lef <= rig:
        for x in range(lef, rig + 1):
            g[top][x] = "."
        for y in range(top, bot + 1):
            g[y][rig] = "."
        if bot - top >= 2:
            for x in range(rig, lef - 1, -1):
                g[bot][x] = "."
        if rig - lef >= 2:
            for y in range(bot, top + 1, -1):
                g[y][lef] = "."
        if lef + 1 < c:
            g[top + 2][lef + 1] = "." if top + 2 <= bot else g[top + 2 - 1][lef]
        top, bot, lef, rig = top + 2, bot - 2, lef + 2, rig - 2
    return place_se(g, rng, far=True)


def perfect(rng, r, c, braid):
    g = [["#" for _ in range(c)] for _ in range(r)]
    cy, cx = (r - 1) // 2, (c - 1) // 2
    seen = [[False] * max(cx, 1) for _ in range(max(cy, 1))]
    stack = [(0, 0)]
    seen[0][0] = True
    g[0][0] = "."
    while stack:
        y, x = stack[-1]
        nb = [(y + dy, x + dx) for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)) if 0 <= y + dy < len(seen) and 0 <= x + dx < len(seen[0]) and not seen[y + dy][x + dx]]
        if not nb:
            stack.pop()
            continue
        ny, nx = rng.choice(nb)
        seen[ny][nx] = True
        g[2 * ny][2 * nx] = "."
        g[y + ny][x + nx] = "."
        stack.append((ny, nx))
    if braid:
        for _ in range(r * c // 30):
            y, x = rng.randrange(r), rng.randrange(c)
            g[y][x] = "."
    return place_se(g, rng, far=rng.random() < 0.5)


def thin(rng, r, c):
    return random_walls(rng, r, c, 0.05)


KINDS = {
    "random": lambda rng: random_walls(rng, rng.randint(30, 60), rng.randint(30, 60), 0.3),
    "dense": lambda rng: random_walls(rng, rng.randint(40, 120), rng.randint(40, 120), 0.40),
    "rooms": lambda rng: rooms(rng, rng.randint(41, 119), rng.randint(41, 119)),
    "open": lambda rng: random_walls(rng, rng.randint(81, 120), rng.randint(81, 120), 0.05),
    "pocket": lambda rng: pocket(rng, rng.randint(40, 120), rng.randint(40, 120)),
    "cave": lambda rng: cave(rng, rng.randint(60, 120), rng.randint(60, 120)),
    "serpentine": lambda rng: serpentine(rng, rng.randint(30, 117), rng.randint(30, 117)),
    "serpentine_any": lambda rng: serpentine_any(rng, rng.randint(30, 117), rng.randint(30, 117)),
    "spiral": lambda rng: spiral(rng, rng.randint(30, 117), rng.randint(30, 117)),
    "perfect": lambda rng: perfect(rng, rng.randint(60, 120), rng.randint(60, 120), False),
    "braided": lambda rng: perfect(rng, rng.randint(60, 120), rng.randint(60, 120), True),
    "thin": lambda rng: thin(rng, *rng.choice([(2, 120), (120, 2), (2, 2), (2, rng.randint(2, 120))])),
    "small": lambda rng: random_walls(rng, rng.randint(2, 40), rng.randint(2, 40), rng.random() * 0.5),
}


def main():
    seed, kind, count = int(sys.argv[1]), sys.argv[2], int(sys.argv[3])
    maxcells = int(sys.argv[4]) if len(sys.argv) > 4 else 250_000
    rng = random.Random(seed)
    mazes, cells = [], 0
    while len(mazes) < count:
        k = rng.choice(list(KINDS)) if kind == "mix" else kind
        g = KINDS[k](rng)
        n = len(g) * len(g[0])
        if cells + n > maxcells:
            break
        cells += n
        mazes.append(g)
    out = [str(len(mazes))]
    for g in mazes:
        out.append(f"{len(g)} {len(g[0])}")
        out.extend("".join(row) for row in g)
    sys.stdout.write("\n".join(out) + "\n")


if __name__ == "__main__":
    main()
