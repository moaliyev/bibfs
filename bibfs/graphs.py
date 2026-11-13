from pathlib import Path

from .search import all_distances

LINKS = Path(__file__).resolve().parents[1] / "data" / "wikispeedia" / "links.tsv"


def make_graph(n, edges):
    nbrs = [set() for _ in range(n)]
    for u, v in edges:
        if u != v:
            nbrs[u].add(v)
            nbrs[v].add(u)
    return [tuple(sorted(s)) for s in nbrs]


def largest_component(adj):
    seen, best = set(), []
    for v in range(len(adj)):
        if v not in seen:
            comp = list(all_distances(adj, v))
            seen.update(comp)
            if len(comp) > len(best):
                best = comp
    new_id = {old: i for i, old in enumerate(sorted(best))}
    return make_graph(
        len(best), [(new_id[u], new_id[w]) for u in best for w in adj[u] if w in new_id]
    )


def path_graph(n):
    return make_graph(n, [(i, i + 1) for i in range(n - 1)])


def grid_graph(side):
    edges = []
    for r in range(side):
        for c in range(side):
            v = r * side + c
            if c + 1 < side:
                edges.append((v, v + 1))
            if r + 1 < side:
                edges.append((v, v + side))
    return make_graph(side * side, edges)


def random_graph(n, k, rng):
    """Random graph with average degree k (largest connected component)."""
    edges = set()
    while len(edges) < round(n * k / 2):
        u, v = rng.randrange(n), rng.randrange(n)
        if u != v:
            edges.add((min(u, v), max(u, v)))
    return largest_component(make_graph(n, edges))


def wikispeedia():
    """Wikipedia link graph; a link in either direction becomes an undirected edge."""
    arcs = []
    for line in open(LINKS, encoding="utf-8"):
        if line.strip() and not line.startswith("#"):
            arcs.append(line.strip().split("\t"))
    ids = {name: i for i, name in enumerate(sorted({x for arc in arcs for x in arc}))}
    return largest_component(make_graph(len(ids), [(ids[a], ids[b]) for a, b in arcs]))
