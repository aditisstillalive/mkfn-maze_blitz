[![bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/aditisstillalive/mkfn-maze_blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/aditisstillalive/mkfn-maze_blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

# 64-Maze Blitz: Fastest Python Solver

Entry for the make.fun bounty [64-Maze Blitz](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142): exact shortest S-to-E paths (or -1) for a batch of up to 64 mazes of up to 120×120, in Python 3.13 with the standard library, fastest CPU time wins.

## How it works

`main.py` reads the one file in `/input` and writes `/output/<id>.out`.

- **Bitset BFS.** Each maze block (R lines of C chars plus LF) becomes one Python big int via `bytes.translate` and `int(s, 2)`; the LF column is the wall pad that stops a step wrapping between rows. One BFS layer is four shifts ORed and masked by the cells not yet reached. S and E expand alternately, so a maze with S or E shut in a pocket ends as soon as that side runs dry.
- **Flat BFS fallback for corridors.** A bitset layer costs the whole grid; a serpentine needs thousands of layers. When the frontier is a corridor (far below the cells a flat BFS clears in the time of one layer), or the layer budget equal to a flat BFS's full cost runs out, the maze is re-solved by a layered BFS over a padded `bytearray`.

## Tools

- `tools/brute.py`: an independent (row, col) BFS used as the oracle.
- `tools/gen.py`: seeded generator for every maze kind in the rules (random, dense, rooms, open, pocket, cave, serpentine, spiral, perfect, braided, thin, small).
- `tools/check.py`: cross-checks `main.run` against the oracle (and the kit's reference outputs) and times it.
- `tools/cputime.py`: CPU time of `main.py` net of a do-nothing Python, run inside the pinned image.
- `tools/ab_flat.py`: a bidirectional flat BFS tried for pass 2. It is exact (0 mismatches against the oracle) and faster on braided mazes and pockets on its own, but in-image it cost more than it saved on serpentines, the heaviest hidden kind (8 hidden-shaped cases: 210.8 ms against 208.3 ms). Not adopted.

```
python3.13 tools/gen.py 7 mix 64 > /tmp/mix.in
python3.13 tools/check.py /tmp/mix.in
```

MIT licensed.
