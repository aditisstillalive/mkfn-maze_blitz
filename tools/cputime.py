"""Time main.py against a do-nothing Python, as make.fun does (CPU net of null).

usage (inside the pinned image, /input and /output mounted):
  python3.13 tools/cputime.py /bot/main.py [runs]
Prints median wall and user+sys CPU for the entry and the null program.
"""
import resource
import subprocess
import sys
import time


def measure(argv, runs):
    walls, cpus = [], []
    for _ in range(runs):
        before = resource.getrusage(resource.RUSAGE_CHILDREN)
        t = time.perf_counter()
        subprocess.run(argv, check=True)
        walls.append(time.perf_counter() - t)
        after = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpus.append(after.ru_utime - before.ru_utime + after.ru_stime - before.ru_stime)
    walls.sort()
    cpus.sort()
    return walls[runs // 2], cpus[runs // 2]


if __name__ == "__main__":
    entry = sys.argv[1]
    runs = int(sys.argv[2]) if len(sys.argv) > 2 else 9
    py = sys.executable
    ew, ec = measure([py, entry], runs)
    nw, nc = measure([py, "-c", "pass"], runs)
    print(f"entry wall {ew * 1000:7.1f} ms  cpu {ec * 1000:7.1f} ms")
    print(f"null  wall {nw * 1000:7.1f} ms  cpu {nc * 1000:7.1f} ms")
    print(f"net   cpu {(ec - nc) * 1000:7.1f} ms")
