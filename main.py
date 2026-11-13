"""BFS vs bidirectional BFS on undirected, unweighted graphs.

Run:  python tests.py   (correctness first)
      python main.py    (experiment; writes results.csv)
"""

import csv
import platform
import random
import sys

from bibfs.experiment import MEM_CAP_MB, REPEATS, TIME_CAP_S, run
from bibfs.graphs import grid_graph, path_graph, random_graph, wikispeedia

SEED = 1


def main():
    rng = random.Random(SEED)
    print(f"Python {sys.version.split()[0]} on {platform.platform()}, seed={SEED}, "
          f"repeats={REPEATS}, caps: {TIME_CAP_S}s/run, {MEM_CAP_MB}MB/query")
    print("Per band: medians over 30 (s, t) pairs, same pairs for both methods.")
    print("explored = vertices put in a visited map; ratio = BiBFS/BFS (lower is better); "
          "speedup = BFS time / BiBFS time.")
    rows = []
    rows += run("Path", path_graph(10_000), rng)
    rows += run("Grid 100x100", grid_graph(100), rng)
    rows += run("Random graph, avg degree 3", random_graph(10_000, 3, rng), rng)
    rows += run("Random graph, avg degree 6", random_graph(10_000, 6, rng), rng)
    rows += run("Wikispeedia (real)", wikispeedia(), rng)

    with open("results.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0].keys())
        w.writeheader()
        w.writerows(rows)
    print(f"\n{len(rows)} pairs written to results.csv")


if __name__ == "__main__":
    main()
