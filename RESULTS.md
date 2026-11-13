# Results: when does searching from both ends help? (PW1 · T02)

Mahammad Aliyev · Nazim Qanizada. ADSA, M1 Data Science and AI, UFAZ, Fall 2026.

These results come from one run of `python main.py` (seed 1, Python 3.14, Windows 11).
The per-pair data are in `results.csv`. The counts of explored vertices are
deterministic. Times change a little from run to run, but the conclusions do not.
The method, the definitions and the proof of the stopping rule are in `README.md`.

## Answer to the research question

Speedup of bidirectional BFS over ordinary BFS (median of 30 pairs per cell; above 1 = bidirectional is faster):

| graph family | short | medium | long |
|---|---|---|---|
| Path | slower (0.7×) | slower (0.6×) | slower (0.6×) |
| Grid | ~1.2× | 1.35× | ~1.15× (mostly within noise) |
| Random, avg degree 3 | ~tie (1.2×, varies by pair) | **30×** | **15×** |
| Random, avg degree 6 | 4× | **20×** | **14×** |
| Wikispeedia (real) | **14×** | **27×** | **7×** |

**Conclusion.**
- Searching from both ends pays off when the number of reachable vertices grows fast
  with distance. This is the case for random graphs and the real Wikipedia graph,
  where bidirectional BFS is 7–30× faster.
- On a grid, where growth is slower, the gain is small (about 1.2–1.35×).
- On a path, where growth is linear, bidirectional BFS is about 1.5× slower. The work
  is the same, so only its extra overhead remains.
- Within a family, the gain is largest at medium distances. At short distances there
  is little to save. At long distances ordinary BFS soon runs out of graph, which caps
  how much work it can waste.

## How to read the full table

| column | meaning |
|---|---|
| d | smallest and largest s–t distance among the 30 pairs in the band |
| explored | vertices put in a visited map before the answer was known (median) |
| ratio | explored by BiBFS ÷ explored by BFS (median of per-pair ratios); below 1 = less work |
| time | per query: median of 5 timed runs; then the median over the 30 pairs |
| speedup | BFS time ÷ BiBFS time (median of per-pair values) |
| IQR | middle 50 % of the 30 speedups; a range that crosses 1 means the result depends on the pair |
| faster | pairs on which BiBFS was faster |
| beyond noise | pairs where the time difference is larger than the run-to-run spread of the 5 repeats |

## Full results

| graph | band | d | explored BFS | explored BiBFS | ratio | time BFS (ms) | time BiBFS (ms) | speedup | IQR | faster | beyond noise |
|---|---|---|---:|---:|---:|---:|---:|---:|---|---:|---:|
| Path (n=10,000, D≈9,999) | short | 1–3 | 5 | 5 | 1.000 | 0.004 | 0.005 | 0.71× | 0.54–0.74 | 0/30 | 25/30 |
| | medium | 4,059–5,935 | 7,144 | 8,918 | 1.352 | 6.202 | 9.327 | 0.61× | 0.47–0.74 | 1/30 | 17/30 |
| | long | 8,011–9,578 | 9,720 | 10,000 | 1.032 | 7.384 | 11.483 | 0.60× | 0.51–0.73 | 3/30 | 17/30 |
| Grid 100×100 (n=10,000, D≈198) | short | 1–3 | 16 | 11 | 0.667 | 0.012 | 0.010 | 1.23× | 0.95–1.37 | 22/30 | 18/30 |
| | medium | 80–117 | 7,774 | 5,727 | 0.761 | 6.928 | 4.678 | 1.35× | 1.08–1.67 | 24/30 | 7/30 |
| | long | 159–178 | 9,992 | 9,537 | 0.960 | 7.518 | 6.639 | 1.15× | 0.94–1.20 | 22/30 | 3/30 |
| Random, deg 3 (n=9,396, D≈19) | short | 1–3 | 17 | 10 | 0.625 | 0.009 | 0.008 | 1.24× | 0.83–2.02 | 19/30 | 24/30 |
| | medium | 8–11 | 6,270 | 282 | 0.053 | 5.028 | 0.154 | 30.38× | 20.60–40.53 | 30/30 | 27/30 |
| | long | 16–17 | 9,396 | 976 | 0.104 | 10.621 | 0.801 | 15.44× | 9.53–32.94 | 30/30 | 28/30 |
| Random, deg 6 (n=9,969, D≈9) | short | 2–3 | 115 | 24 | 0.232 | 0.095 | 0.021 | 4.30× | 2.93–4.87 | 28/30 | 27/30 |
| | medium | 4–5 | 2,567 | 140 | 0.055 | 1.561 | 0.078 | 19.89× | 17.42–23.42 | 30/30 | 30/30 |
| | long | 8 | 9,967 | 1,534 | 0.154 | 11.454 | 0.871 | 13.99× | 11.33–21.80 | 30/30 | 29/30 |
| Wikispeedia (n=4,589, m=106,534, D≈5) | short | 2 | 667 | 47 | 0.067 | 0.453 | 0.026 | 14.21× | 8.56–24.88 | 30/30 | 27/30 |
| | medium | 3 | 3,210 | 145 | 0.044 | 2.165 | 0.068 | 27.06× | 18.74–39.28 | 30/30 | 27/30 |
| | long | 4 | 4,581 | 2,076 | 0.452 | 8.310 | 1.271 | 7.31× | 6.01–10.28 | 30/30 | 27/30 |

No run went over the time cap (2 s) or the memory cap (100 MB).
Both methods returned the true distance on all 450 pairs.

## Graph by graph

### Path: bidirectional loses
- Speedup is 0.60–0.71×, so BiBFS is about 1.5× slower. It is faster on only 0–3 of
  the 30 pairs in each band.
- The ratio is 1.0 or worse. On a line, two half-searches cover as much as one full search.
- At medium distance the ratio is 1.35. When s is near an end of the path, the search
  from t wastes work going away from s.
- Short band: "beyond noise" is 25/30, so the small loss is real. It comes from the
  overhead of two queues and two dictionaries.

### Grid: small gain, and it fades
- Speedup is 1.15–1.35×.
- The ratio rises toward 1 at long distance (0.96). Long pairs sit near the corners, and
  a BFS from a corner hits the edge of the grid, so it cannot waste much.
- "Beyond noise" is only 7/30 at medium and 3/30 at long distance. Most of these
  differences are close to the timing jitter, so the gain is weak.
- At long distance the IQR (0.94–1.20) crosses 1, so some pairs are slower.

### Random graphs: big win, except at short distance
- Medium and long distances: 14–30× faster, on 30/30 pairs, almost all beyond noise.
  The number of reachable vertices multiplies at each step, so two half-searches are
  far cheaper than one full search.
- Degree 3, short distance: 1.24×, but faster on only 19/30 pairs, and the IQR
  (0.83–2.02) crosses 1. At 1–3 steps there is little to save, and the result depends
  on the pair.
- Degree 6 wins even at short distance (4.3×). More neighbours per vertex means faster growth.
- The speedup peaks at medium distance. At long distance ordinary BFS has already
  covered the whole graph (all 9,396 vertices for degree 3), so it cannot get much
  more expensive.

### Wikispeedia: big win at every distance
- Speedup is 7–27×, with 30/30 pairs faster in every band.
- Short (distance 2): BFS visits 667 articles, BiBFS visits 47. Hub articles make BFS
  fan out very quickly.
- Long (distance 4): the ratio is 0.45, but the speedup is 7.3×. BiBFS discovers its
  last layer but never reads those vertices' links. Time follows links read, not
  vertices reached, so the time saving is bigger than the explored saving.

## Hypotheses (see README)

| | prediction | verdict |
|---|---|---|
| H1 | Path: no saving in explored vertices; BiBFS is slower | **confirmed**: ratio 1.00–1.35, speedup 0.60–0.71× |
| H2 | Grid: constant-factor saving that does not grow with distance | **confirmed**: 1.15–1.35×; the saving shrinks at long distance |
| H3 | Random graphs: saving grows with distance, > 5× at medium/long | **confirmed**: 14–30×; largest at medium, not long |
| H4 | Wikispeedia behaves like the random graphs | **confirmed**: 7–27×; a large gain already at short distance (hubs) |
| H5 | Time saving differs from explored saving | **confirmed**: e.g. Wikispeedia long, ratio 0.45 but 7.3× faster; path, ratio ≈ 1 but 1.5× slower |

## Limitations

- **Python timings.** These measure an interpreter. Constant overheads such as the extra
  dictionary lookup weigh more than they would in C, so the losses on the path and at
  short distance are partly a Python effect.
- **Long band on random graphs.** Distances equal to the diameter almost never occur,
  so "long" there means 0.8·D in practice (e.g. d = 8 when D = 9).
- **The diameter is an estimate.** It comes from a double-sweep BFS, which gives a lower
  bound that is usually exact.
- **Unreachable targets were not tested.** Only the largest connected component is used,
  so every pair has a path.
