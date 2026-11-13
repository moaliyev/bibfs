import gc
import math
import time
import tracemalloc

from .search import all_distances, bfs, bidirectional_bfs

TIME_CAP_S = 2.0  # a run slower than this is flagged "timeout" (kept, reported, left out of stats)
MEM_CAP_MB = 100  # a query using more memory than this is flagged "memcap"
REPEATS = 5  # timed runs per method per pair; the median is reported


def distance_bands(adj, rng):
    d0 = all_distances(adj, rng.randrange(len(adj)))
    D = max(all_distances(adj, max(d0, key=d0.get)).values())
    short_hi = min(3, math.ceil(D / 3))
    med = (max(short_hi + 1, math.ceil(0.4 * D)), math.floor(0.6 * D))
    long = (max(med[1] + 1, math.ceil(0.8 * D)), D)
    return D, {"short": (1, short_hi), "medium": med, "long": long}


def pick_pairs(adj, bands, per_band, rng, max_sources=3000):
    pairs = {b: [] for b in bands}
    for _ in range(max_sources):
        if all(len(p) >= per_band for p in pairs.values()):
            break
        s = rng.randrange(len(adj))
        dist = all_distances(adj, s)
        for b, (lo, hi) in bands.items():
            targets = [v for v, d in dist.items() if lo <= d <= hi]
            if targets and len(pairs[b]) < per_band:
                t = rng.choice(targets)
                pairs[b].append((s, t, dist[t]))
    return pairs


def measure(f, adj, s, t):
    """One untimed run under tracemalloc (peak memory), then REPEATS timed runs
    with gc off. Returns (median seconds, run-to-run spread, peak MB, slowest run)."""
    tracemalloc.start()
    f(adj, s, t)
    peak_mb = tracemalloc.get_traced_memory()[1] / 2**20
    tracemalloc.stop()
    times = []
    for _ in range(REPEATS):
        gc.disable()
        t0 = time.perf_counter()
        f(adj, s, t)
        times.append(time.perf_counter() - t0)
        gc.enable()
    times.sort()
    med = times[len(times) // 2]
    return med, (times[-1] - times[0]) / med, peak_mb, times[-1]


def median(xs):
    return sorted(xs)[len(xs) // 2]


def quartiles(xs):
    xs = sorted(xs)
    return xs[len(xs) // 4], xs[(3 * len(xs)) // 4]


def run(name, adj, rng, per_band=30):
    D, bands = distance_bands(adj, rng)
    m = sum(len(nb) for nb in adj) // 2
    print(f"\n{name}: n={len(adj)}, m={m}, diameter~{D}")
    rows = []
    for band, plist in pick_pairs(adj, bands, per_band, rng).items():
        ok = []
        for s, t, d in plist:
            bfs(adj, s, t), bidirectional_bfs(adj, s, t)  # warm-up
            d1, e1 = bfs(adj, s, t)
            d2, e2 = bidirectional_bfs(adj, s, t)
            assert d1 == d2 == d, (s, t, d1, d2, d)
            t1, spread1, mem1, max1 = measure(bfs, adj, s, t)
            t2, spread2, mem2, max2 = measure(bidirectional_bfs, adj, s, t)
            status = "ok"
            if max(max1, max2) > TIME_CAP_S:
                status = "timeout"
            elif max(mem1, mem2) > MEM_CAP_MB:
                status = "memcap"
            row = dict(graph=name, band=band, s=s, t=t, dist=d, status=status,
                       explored_bfs=e1, explored_bibfs=e2,
                       time_bfs_ms=t1 * 1e3, time_bibfs_ms=t2 * 1e3,
                       mem_bfs_mb=mem1, mem_bibfs_mb=mem2,
                       speedup=t1 / t2, noise=max(spread1, spread2))
            rows.append(row)
            if status == "ok":
                ok.append(row)
        flagged = len(plist) - len(ok)
        if not ok:
            print(f"  {band:<7} no usable pairs ({flagged} flagged)")
            continue
        sp = [r["speedup"] for r in ok]
        q1, q3 = quartiles(sp)
        faster = sum(x > 1 for x in sp)
        beyond = sum(abs(1 - 1 / r["speedup"]) > r["noise"] for r in ok)
        drange = f"d={min(r['dist'] for r in ok)}-{max(r['dist'] for r in ok)}"
        print(
            f"  {band:<7} {drange:<12} "
            f"explored BFS={median([r['explored_bfs'] for r in ok]):>6} "
            f"BiBFS={median([r['explored_bibfs'] for r in ok]):>6} "
            f"(ratio {median([r['explored_bibfs'] / r['explored_bfs'] for r in ok]):.3f})  "
            f"time BFS={median([r['time_bfs_ms'] for r in ok]):7.3f} ms "
            f"BiBFS={median([r['time_bibfs_ms'] for r in ok]):7.3f} ms  "
            f"speedup={median(sp):5.2f}x [IQR {q1:.2f}-{q3:.2f}]  "
            f"faster {faster}/{len(ok)}, beyond noise {beyond}/{len(ok)}"
            + (f", FLAGGED {flagged}" if flagged else "")
        )
    return rows
