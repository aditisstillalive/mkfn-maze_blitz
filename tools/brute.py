"""Brute-force reference: plain BFS over (row, col) pairs with a deque.

Written separately from main.py's bitset search so the two can cross-check.
usage: python3 tools/brute.py < maze.in > maze.out
"""
import sys
from collections import deque


def parse(text):
    lines = text.split("\n")
    t = int(lines[0])
    i = 1
    mazes = []
    for _ in range(t):
        r, c = map(int, lines[i].split())
        grid = lines[i + 1 : i + 1 + r]
        assert all(len(row) == c for row in grid), "row length"
        mazes.append(grid)
        i += 1 + r
    return mazes


def shortest(grid):
    r, c = len(grid), len(grid[0])
    start = goal = None
    for y in range(r):
        for x in range(c):
            if grid[y][x] == "S":
                start = (y, x)
            elif grid[y][x] == "E":
                goal = (y, x)
    dist = {start: 0}
    q = deque([start])
    while q:
        y, x = q.popleft()
        if (y, x) == goal:
            return dist[(y, x)]
        for dy, dx in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            ny, nx = y + dy, x + dx
            if 0 <= ny < r and 0 <= nx < c and grid[ny][nx] != "#" and (ny, nx) not in dist:
                dist[(ny, nx)] = dist[(y, x)] + 1
                q.append((ny, nx))
    return -1


def answers(text):
    return [shortest(g) for g in parse(text)]


if __name__ == "__main__":
    print("\n".join(map(str, answers(sys.stdin.read()))))
