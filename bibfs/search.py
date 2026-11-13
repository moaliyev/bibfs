from .queue import ArrayQueue


def bfs(adj, s, t):
    """Ordinary BFS from s, stops when t is discovered. Returns (distance, explored)."""
    if s == t:
        return 0, 1
    dist = {s: 0}
    q = ArrayQueue()
    q.enqueue(s)
    while len(q):
        u = q.dequeue()
        for w in adj[u]:
            if w not in dist:
                dist[w] = dist[u] + 1
                if w == t:
                    return dist[w], len(dist)
                q.enqueue(w)
    return None, len(dist)


def bidirectional_bfs(adj, s, t):
    """Two BFS (from s and from t), one complete layer per turn.
    Stops at the first vertex reached by both sides. Returns (distance, explored)."""
    if s == t:
        return 0, 1
    dist = ({s: 0}, {t: 0})
    queues = (ArrayQueue(), ArrayQueue())
    queues[0].enqueue(s)
    queues[1].enqueue(t)
    side = 0
    while len(queues[0]) and len(queues[1]):
        q, mine, other = queues[side], dist[side], dist[1 - side]
        for _ in range(len(q)):
            u = q.dequeue()
            for w in adj[u]:
                if w not in mine:
                    if w in other:
                        return mine[u] + 1 + other[w], len(dist[0]) + len(dist[1])
                    mine[w] = mine[u] + 1
                    q.enqueue(w)
        side = 1 - side
    return None, len(dist[0]) + len(dist[1])


def naive_bidirectional_bfs(adj, s, t):
    """WRONG on purpose: alternates one vertex per turn instead of one layer.
    Only used to show why the layer rule matters (see tests.py)."""
    if s == t:
        return 0, 1
    dist = ({s: 0}, {t: 0})
    queues = (ArrayQueue(), ArrayQueue())
    queues[0].enqueue(s)
    queues[1].enqueue(t)
    side = 0
    while len(queues[0]) and len(queues[1]):
        q, mine, other = queues[side], dist[side], dist[1 - side]
        u = q.dequeue()
        for w in adj[u]:
            if w not in mine:
                if w in other:
                    return mine[u] + 1 + other[w], len(dist[0]) + len(dist[1])
                mine[w] = mine[u] + 1
                q.enqueue(w)
        side = 1 - side
    return None, len(dist[0]) + len(dist[1])


def all_distances(adj, s):
    """Full BFS from s: distance to every reachable vertex (setup only, never timed)."""
    dist = {s: 0}
    q = ArrayQueue()
    q.enqueue(s)
    while len(q):
        u = q.dequeue()
        for w in adj[u]:
            if w not in dist:
                dist[w] = dist[u] + 1
                q.enqueue(w)
    return dist
