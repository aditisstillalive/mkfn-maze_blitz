"""Time main.py against a do-nothing Python, as make.fun does (CPU net of null).

usage (inside the pinned image, /input and /output mounted):
  python3.13 tools/cputime.py <rounds> /bot/main.py [/other/main.py ...]
Each round runs the null program (python3 -P -s -c pass) and then every entry
once, with the grader's flags (python3 -P -s <entry>). An entry's time for the
round is its user+sys CPU minus that round's null; the median over rounds is
printed per entry, in ms. Interleaving keeps slow drift of the machine out of
the comparison, and several entries can be compared on the same input.
"""
import resource
import subprocess
import sys


def cpu(argv):
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    subprocess.run(argv, check=True)
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    return after.ru_utime - before.ru_utime + after.ru_stime - before.ru_stime


if __name__ == "__main__":
    rounds = int(sys.argv[1])
    entries = sys.argv[2:]
    py = sys.executable
    nets = [[] for _ in entries]
    for _ in range(rounds):
        null = cpu([py, "-P", "-s", "-c", "pass"])
        for i, entry in enumerate(entries):
            nets[i].append(cpu([py, "-P", "-s", entry]) - null)
    for entry, times in zip(entries, nets):
        times.sort()
        print(f"{times[len(times) // 2] * 1000:7.2f} ms  {entry}")
