# When does searching from both ends help? (PW1 · T02)

Mahammad Aliyev · Nazim Qanizada. ADSA, M1 Data Science and AI, UFAZ, Fall 2026.

**Question.** How do source–target distance and graph family (including a real
graph) change the explored vertices and runtime of bidirectional BFS compared
with ordinary BFS on undirected unweighted graphs?

## Run

```bash
python tests.py    # correctness first (~1 s)
python main.py     # experiment (~40 s), prints tables, writes results.csv
```

Python 3, standard library only.

```
main.py              entry point: seed, graphs, results.csv
tests.py             hand-checked examples, naive-rule counterexample, Floyd-Warshall oracle
bibfs/
  queue.py           ArrayQueue: FIFO on a circular array, doubles when full; O(1) amortised
  search.py          bfs, bidirectional_bfs, naive_bidirectional_bfs, all_distances
  graphs.py          path, grid, random graph, Wikispeedia loader, largest component
  experiment.py      distance bands, pair selection, timing, caps, statistics
```

Graph representation: an adjacency list (`list` of sorted `tuple`s), with no
self-loops and no duplicate edges. Looking up a vertex's neighbours takes O(1).

## Graphs

| graph | why |
|---|---|
| Path, n = 10,000 | linear growth: both ends cannot save anything (control) |
| Grid 100 × 100 | quadratic growth (~2r² vertices within r): constant-factor saving |
| Random, avg degree 3 and 6 (largest component of n = 10,000) | exponential growth: big savings expected |
| Wikispeedia (4,589 articles, 106,534 edges) | real Wikipedia link graph, small-world with hubs |

**Real graph.** Wikispeedia comes from SNAP (<https://snap.stanford.edu/data/wikispeedia.html>)
and is stored in `data/wikispeedia/`. A link is treated as undirected if it goes in
**either** direction: "how many clicks apart are two articles" is a symmetric question,
and this keeps every relation. Only the largest connected component is used.

## Definitions

- **Distance bands**, from the estimated diameter D (double-sweep BFS):
  - short = 1 … min(3, ⌈D/3⌉)
  - medium = ⌈0.4D⌉ … ⌊0.6D⌋
  - long = ⌈0.8D⌉ … D
- **Pairs.** For each band, 30 random (s, t) pairs whose distance falls in the band.
  Both methods run on the same pairs.
- **Explored** = vertices put in a visited map, counting both maps for BiBFS. Both
  methods stop as soon as the answer is known: BFS when t is *discovered*, BiBFS at
  the first meeting vertex. This keeps the comparison fair.

## Stopping rule and why it is correct

BiBFS alternates between the two sides and expands **one complete layer** per turn.
It stops at the first newly reached vertex w that the other side has already visited,
and answers dist(s,w) + dist(w,t).

**Proof.**
1. After every turn, each side's visited set is exactly the ball of radius r around
   its start (r_s around s, r_t around t), because layers are always expanded completely.
2. Before the final turn, the two balls do not overlap. Otherwise the search would
   have stopped earlier.
3. So d(s,t) ≥ r_s + r_t + 1.
4. The path that is found has length r_s + 1 + d(w,t) ≤ r_s + 1 + r_t.
5. By step 3, this length is also at most d(s,t), so the path is a shortest path. ∎

**Naive rule that fails** (`naive_bidirectional_bfs`, test `test_naive_rule_fails`).
If the sides alternate **one vertex** per turn instead of one layer, the search can
stop while a layer is only half explored:

```
        2 - 3
       /     \
  s=0         1 - 5=t
       \     /
         4
```

The naive search meets at vertex 3 and answers 4 (path 0-2-3-1-5). The true answer
is 3 (path 0-4-1-5).

## Hypotheses (from the ball-growth argument)

BFS explores about B(d) vertices, where B(r) is the number of vertices within
distance r. BiBFS explores about 2·B(d/2).

| | prediction |
|---|---|
| H1 | Path: no saving in explored vertices; BiBFS is slower because of its overhead. |
| H2 | Grid: a constant-factor saving that does not grow with distance. |
| H3 | Random graphs: the saving grows with distance and is large (> 5×) at medium/long distances. |
| H4 | Wikispeedia behaves like the random graphs. |
| H5 | The time saving differs from the saving in explored vertices (two-side overhead vs. unexpanded last layer). |

## Protocol

- **Correctness first.** `tests.py` checks:
  - hand examples, with explored counts worked out on paper
  - the naive-rule counterexample
  - all pairs of 200 small random graphs and the generated families, against
    Floyd–Warshall, an independent algorithm
  - the queue against `collections.deque`

  `main.py` also asserts that both methods return the true distance on every pair.
- **Timing.** Graphs and pairs are prepared outside the timed part. For every pair:
  1. one untimed warm-up
  2. one untimed run under `tracemalloc` to measure peak memory
  3. 5 timed runs with `perf_counter` and gc switched off; the median is reported
- **Limits.** A run longer than 2 s is flagged `timeout`, and a query above 100 MB is
  flagged `memcap`. Flagged pairs are kept in `results.csv`, counted in the printed
  table and left out of the statistics.
- **Statistics.** Each band reports:
  - medians and the interquartile range of the speedup
  - how many pairs BiBFS was faster on
  - "beyond noise": pairs where |1 − time ratio| is larger than the run-to-run
    spread (max − min) / median of the repeats
- **Reproducibility.** Fixed seed (`SEED = 1` in `main.py`). The Python version and
  platform are printed at the start of the output.
