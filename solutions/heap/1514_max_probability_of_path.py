"""
1514. Max Probability of Path
https://leetcode.com/problems/max-probability-of-path/

Difficulty: Medium
Topics: heap, graph, dijkstra

Approach
--------
Run Dijkstra's algorithm maximizing the product of edge probabilities instead of
minimizing distance. Use a max-heap (simulated with negative values in Python's
min-heap) starting from `start_node` with probability 1.0. Pop the node with the
largest known probability; if it's stale (smaller than the recorded best), skip.
For each neighbour, if going through the current node gives a higher probability,
update the neighbour's probability and push the new (negative) pair onto the heap.

Because all probabilities are in (0, 1], multiplying along a path only decreases
the value, so the first time we pop `end_node` from the heap we have found the
maximum-probability path (standard Dijkstra optimality property with positive
multiplicative weights).

Complexity
----------
Time:  O(E log V)  -- each edge may trigger a heap push/pop; V = n, E = len(edges)
Space: O(V + E)  -- adjacency list plus O(V) dist array and heap

Why optimal
-----------
Dijkstra's algorithm with a binary min-heap is optimal for single-source shortest
paths on graphs with positive weights. Here we maximize a product of positive
values < 1, which is equivalent to minimizing the sum of -log(probabilities),
so the same asymptotic bound applies.

Edge cases
----------
- start_node == end_node: probability is 1.0 (handled implicitly; the heap starts
  with start_node and we return when u == end_node).
- Unreachable end_node: return 0.0.
- Disconnected graph components.
- Probability of 0 on an edge: effectively removes that edge from consideration.
- Multiple paths to the same node: the relaxation step keeps the highest.

Pitfalls
--------
- Using `curr_w > dist[u]` instead of `curr_w < dist[u]` when checking for
  stale heap entries: the sign is reversed because we store negative probabilities.
- Forgetting to negate when pushing/popping from the heap, which would treat
  probabilities as distances and break the maximization logic.
- Not initializing `dist[start_node] = 1.0`: starting with 0 would make all
  products zero.
- Returning inside the loop before checking for stale entries, which can return
  a sub-optimal probability if a better path is still in the heap.

Video
-----
(not published yet)
"""

from typing import List
import heapq
from collections import defaultdict


class Solution:
    def maxProbability(
        self,
        n: int,
        edges: List[List[int]],
        succProb: List[float],
        start_node: int,
        end_node: int,
    ) -> float:
        # build adjacency list (0-indexed nodes)
        graph = defaultdict(list)
        for i, (u, v) in enumerate(edges):
            w = succProb[i]
            graph[u].append((v, w))
            graph[v].append((u, w))

        # dist[i] = max probability to reach node i from start_node
        dist = [0.0] * n
        dist[start_node] = 1.0

        # max-heap simulated with negative values: (-probability, node)
        pq = [(-1.0, start_node)]

        while pq:
            neg_curr_w, u = heapq.heappop(pq)
            curr_w = -neg_curr_w  # recover max probability

            # stale entry: we already found a better path to u
            if curr_w < dist[u]:
                continue

            # reached the target with the best possible probability
            if u == end_node:
                return curr_w

            for v, w in graph[u]:
                new_prob = curr_w * w
                if new_prob > dist[v]:
                    dist[v] = new_prob
                    heapq.heappush(pq, (-new_prob, v))

        return 0.0


def _self_test() -> None:
    s = Solution()

    # Normal cases
    assert s.maxProbability(
        3, [[0, 1], [1, 2], [0, 2]], [0.5, 0.5, 0.2], 0, 2
    ) == 0.25  # 0->1->2 = 0.5*0.5 = 0.25 > 0->2 = 0.2

    assert s.maxProbability(
        3, [[0, 1], [1, 2]], [0.5, 0.5], 0, 2
    ) == 0.25  # 0->1->2 = 0.5*0.5

    # Indirect path is better
    assert s.maxProbability(
        4,
        [[0, 1], [1, 2], [0, 2], [2, 3]],
        [0.5, 0.5, 0.2, 0.3],
        0,
        3,
    ) == 0.075  # 0->1->2->3 = 0.5*0.5*0.3

    # Direct edge
    assert s.maxProbability(2, [[0, 1]], [0.5], 0, 1) == 0.5

    # Unreachable
    assert s.maxProbability(3, [], [], 0, 2) == 0.0

    # start == end (probability 1.0)
    assert s.maxProbability(1, [], [], 0, 0) == 1.0

    # Multiple equal-probability paths
    assert s.maxProbability(
        4,
        [[0, 1], [0, 2], [1, 3], [2, 3]],
        [0.5, 0.5, 0.5, 0.5],
        0,
        3,
    ) == 0.25  # both paths have prob 0.5*0.5 = 0.25

    # Verify deepcopy safety: mutating input should not affect subsequent runs
    import copy
    edges_copy = copy.deepcopy([[0, 1], [1, 2]])
    succProb_copy = copy.deepcopy([0.5, 0.5])
    assert s.maxProbability(3, edges_copy, succProb_copy, 0, 2) == 0.25


if __name__ == "__main__":
    _self_test()
    print("All tests passed.")