"""Correctness checks. Run: python tests.py

Oracle: Floyd-Warshall all-pairs distances, an independent algorithm
(no BFS, no queue) used only here.
"""

import random
import unittest
from collections import deque

from bibfs.graphs import grid_graph, make_graph, path_graph, random_graph
from bibfs.queue import ArrayQueue
from bibfs.search import bfs, bidirectional_bfs, naive_bidirectional_bfs

SEARCHES = (bfs, bidirectional_bfs)
INF = float("inf")


def floyd_warshall(adj):
    n = len(adj)
    d = [[0 if i == j else INF for j in range(n)] for i in range(n)]
    for u in range(n):
        for w in adj[u]:
            d[u][w] = 1
    for k in range(n):
        for i in range(n):
            for j in range(n):
                if d[i][k] + d[k][j] < d[i][j]:
                    d[i][j] = d[i][k] + d[k][j]
    return d


class TestQueue(unittest.TestCase):
    def test_fifo_and_empty(self):
        q = ArrayQueue()
        for x in [3, 1, 4]:
            q.enqueue(x)
        self.assertEqual([q.dequeue() for _ in range(3)], [3, 1, 4])
        with self.assertRaises(IndexError):
            q.dequeue()

    def test_against_deque(self):  # covers wrap-around and growth
        rng, q, ref = random.Random(0), ArrayQueue(), deque()
        for i in range(10_000):
            if ref and rng.random() < 0.45:
                self.assertEqual(q.dequeue(), ref.popleft())
            else:
                q.enqueue(i)
                ref.append(i)
            self.assertEqual(len(q), len(ref))


class TestHandExamples(unittest.TestCase):
    def test_small_cases(self):
        path5 = path_graph(5)  # 0-1-2-3-4
        cycle7 = make_graph(7, [(i, (i + 1) % 7) for i in range(7)])
        two_parts = make_graph(4, [(0, 1), (2, 3)])
        for f in SEARCHES:
            self.assertEqual(f(path5, 2, 2)[0], 0)  # s == t
            self.assertEqual(f(path5, 0, 1)[0], 1)  # neighbours
            self.assertEqual(f(path5, 0, 4)[0], 4)
            self.assertEqual(f(cycle7, 0, 3)[0], 3)
            self.assertEqual(f(cycle7, 0, 4)[0], 3)  # shorter way round
            self.assertIsNone(f(two_parts, 0, 3)[0])  # unreachable

    def test_explored_counts(self):
        # 0-1-2-3-4, s=0, t=4. BFS visits 0..4 = 5.
        # BiBFS: fwd {0}->1, bwd {4}->3, fwd {1}->2, bwd {3} sees 2 -> stop. Visited {0,1,2}+{4,3} = 5.
        g = path_graph(5)
        self.assertEqual(bfs(g, 0, 4), (4, 5))
        self.assertEqual(bidirectional_bfs(g, 0, 4), (4, 5))

    def test_naive_rule_fails(self):
        #        2 - 3
        #       /     \
        #  s=0         1 - 5=t      shortest: 0-4-1-5 (3 edges)
        #       \     /
        #         4
        # Naive (one vertex per turn) meets at 3 and answers 4 (path 0-2-3-1-5).
        g = make_graph(6, [(0, 2), (0, 4), (1, 3), (1, 4), (1, 5), (2, 3)])
        self.assertEqual(naive_bidirectional_bfs(g, 0, 5)[0], 4)
        self.assertEqual(bidirectional_bfs(g, 0, 5)[0], 3)
        self.assertEqual(bfs(g, 0, 5)[0], 3)


class TestOracle(unittest.TestCase):
    def check_all_pairs(self, adj):
        d = floyd_warshall(adj)
        for s in range(len(adj)):
            for t in range(len(adj)):
                want = None if d[s][t] == INF else d[s][t]
                for f in SEARCHES:
                    self.assertEqual(f(adj, s, t)[0], want, (f.__name__, s, t))

    def test_random_small_graphs(self):
        rng = random.Random(1)
        for _ in range(200):
            n = rng.randrange(1, 15)
            p = rng.choice([0.1, 0.2, 0.4])
            edges = [(u, v) for u in range(n) for v in range(u + 1, n) if rng.random() < p]
            self.check_all_pairs(make_graph(n, edges))

    def test_families(self):
        for adj in (path_graph(30), grid_graph(6), random_graph(60, 3, random.Random(2))):
            self.check_all_pairs(adj)


class TestGraphs(unittest.TestCase):
    def test_builders(self):
        self.assertEqual(make_graph(3, [(0, 1), (1, 0), (1, 1)]), [(1,), (0,), ()])
        g = grid_graph(5)
        self.assertEqual((len(g), sum(map(len, g)) // 2), (25, 40))
        d = floyd_warshall(random_graph(200, 3, random.Random(3)))
        self.assertTrue(all(x != INF for row in d for x in row))  # connected


if __name__ == "__main__":
    unittest.main(verbosity=2)
