[![bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/aditisstillalive/mkfn-maze_blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/aditisstillalive/mkfn-maze_blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

# 64-Maze Blitz: Fastest Python Solver

Entry for the make.fun bounty [64-Maze Blitz](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142): exact shortest S-to-E paths (or -1) for a batch of up to 64 mazes of up to 120×120, in Python 3.13 with the standard library, fastest CPU time wins.

## How it works

`main.py` answers every regular `.in` file in `/input` in sorted order, each to `/output/<stem>.out`. If there is none, it takes every regular non-hidden file. If there is still none, it reads stdin and writes stdout, which is what the listing's sample check uses.

Defensive input handling:
- CRLF is read as LF, and a missing final LF is tolerated.
- An empty batch (`t = 0`, a bare `0` or an empty file) writes an empty answer.
- A maze with no S or no E answers -1.

- **Bitset BFS.** Each maze block (R lines of C chars plus LF) becomes one Python big int via `bytes.translate` and `int(s, 2)`; the LF column is the wall pad that stops a step wrapping between rows. One BFS layer is four shifts ORed and masked by the cells not yet reached. S and E expand alternately (one loop body, sides swapped each half-layer), so a maze with S or E shut in a pocket ends as soon as that side runs dry.
- **Flat BFS fallback for corridors.** A bitset layer costs the whole grid; a serpentine needs thousands of layers. The frontier is checked at half-layer 8 and every 16 after: thin twice in a row (under a third of the cells a flat BFS clears in the time of two half-layers), or past a layer budget equal to a flat BFS's full cost, and the maze is re-solved by a layered BFS over a padded list of cell flags.
- **Corridor hops.** Where straight one-cell-wide corridors of 2+ cells (S and E excluded) hold at least a quarter of the open cells, the flat BFS walks each corridor it enters to its far end in a tight loop and queues that end at its true distance, instead of spending a BFS layer per cell. Only a corridor's two end cells are marked, since its inner cells can only be entered through them.
- **Short code.** Python compiles `main.py` on every run (the grader runs `python3 -P -s main.py`, no bytecode cache), about 1.4 ms of CPU, so every statement costs compile time on every test. A lazily imported second module was measured and rejected: the import machinery costs more (3.9 ms in-image) than compiling the code inline (1.5 ms).

## Tools

- `tools/brute.py`: an independent (row, col) BFS used as the oracle.
- `tools/gen.py`: seeded generator for every maze kind in the rules (random, dense, rooms, open, pocket, cave, serpentine, spiral, perfect, braided, thin, small).
- `tools/check.py`: cross-checks `main.run` against the oracle (and the kit's reference outputs) and times it.
- `tools/test_main.py`: exact-string tests of whole outputs: the brief example, CRLF input, no final LF, a missing S or E, 1×1 mazes, t=0, an empty file, no wrapping at row ends, and the `/input` file-selection rules.
- `tools/cputime.py`: CPU time of one or more entries net of a do-nothing Python, run inside the pinned image with the grader's flags (`-P -s`), interleaved round by round, median per entry.
- `tools/ab_flat.py`: a bidirectional flat BFS tried for pass 2. It is exact (0 mismatches against the oracle) and faster on braided mazes and pockets on its own, but in-image it cost more than it saved on serpentines, the heaviest hidden kind (8 hidden-shaped cases: 210.8 ms against 208.3 ms). Not adopted. The script now compares it with the pass-3 `flat_bfs`.

```
python3.13 tools/gen.py 7 mix 64 > /tmp/mix.in
python3.13 tools/check.py /tmp/mix.in
docker run --rm --cpus=1 -v "$PWD":/bot:ro -v /tmp/in:/input:ro -v /tmp/out:/output \
  python:3.13 python3.13 /bot/tools/cputime.py 31 /bot/main.py
```

MIT licensed.
