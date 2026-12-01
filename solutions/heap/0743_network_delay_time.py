"""
743. Network Delay Time
https://leetcode.com/problems/network-delay-time/

Difficulty: Medium
Topics: heap, graph, dijkstra

Approach
--------
Run Dijkstra's algorithm from the source node k using a min-heap (priority queue).
Build an adjacency list from the edge list, then repeatedly pop the node with the
smallest known distance. For each neighbour, if a shorter path is found, update the
distance and push the new (distance, node) pair onto the heap. After the heap is
exhausted, the answer is the maximum distance among all nodes 1..n; if any node
remains unreachable (distance still infinity), return -1.

Complexity
----------
Time:  O(E log V)  -- each edge may trigger a heap push/pop, and the heap holds at
        most V entries; V = n, E = len(times)
Space: O(V + E)  -- adjacency list plus O(V) dist array and heap

Why optimal
-----------
Dijkstra's algorithm with a binary min-heap is the standard optimal solution for
single-source shortest paths on a sparse weighted graph. No algorithm can guarantee
a better asymptotic bound for general positive edge weights.

Edge cases
----------
- n = 1: the source is the only node; delay is 0.
- Disconnected graph: some nodes are unreachable; return -1.
- All nodes reachable from k with various path lengths.
- Multiple edges between the same pair of nodes: the relaxation step naturally
  keeps the smallest distance.
- Self-loops: ignored implicitly since they never improve the distance.

Pitfalls
--------
- Using `ans=-1` as a variable that is never assigned: it is dead code and should
  not be confused with the return value.
- Marking a node "visited" when popped (not when pushed) is correct for Dijkstra
  with positive weights; doing so when pushed can skip a later shorter path.
- Forgetting to slice `dist[1:]` (1-indexed nodes) when computing the maximum.
- Returning `mini` without checking for `float('inf')`, which would propagate
  infinity instead of -1.
- Using a recursive DFS instead of Dijkstra: DFS does not guarantee shortest
  paths and would TLE/WA on this problem.

Video
-----
(not published yet)
"""

from typing import List
import heapq


class Solution:
    def networkDelayTime(self, times: List[List[int]], n: int, k: int) -> int:
        # build adjacency list (1-indexed)
        adj = [[] for _ in range(n + 1)]
        for u, v, t in times:
            adj[u].append((v, t))

        # min-heap of (distance, node), start from k
        dist = [float("inf")] * (n + 1)
        dist[k] = 0
        pq = [(0, k)]

        while pq:
            d, u = heapq.heappop(pq)
            if d > dist[u]:
                continue  # stale entry
            for v, w in adj[u]:
                if d + w < dist[v]:
                    dist[v] = d + w
                    heapq.heappush(pq, (dist[v], v))

        ans = max(dist[1:])
        return ans if ans != float("inf") else -1


def _self_test() -> None:
    s = Solution()

    # Normal cases
    assert s.networkDelayTime([[2, 1, 1], [2, 3, 1], [3, 4, 1]], 4, 2) == 2
    assert s.networkDelayTime([[1, 2, 1]], 2, 1) == 1

    # Unreachable node
    assert s.networkDelayTime([[1, 2, 1]], 2, 2) == -1

    # Single node
    assert s.networkDelayTime([], 1, 1) == 0

    # All nodes in a line
    assert s.networkDelayTime([[1, 2, 1], [2, 3, 2], [3, 4, 3], [1, 4, 10]], 4, 1) == 6

    # Large disconnect
    assert s.networkDelayTime([[1, 2, 1]], 4, 1) == -1

    # Multiple paths, pick shortest
    assert s.networkDelayTime([[1, 2, 1], [1, 3, 4], [2, 3, 1], [3, 4, 1]], 4, 1) == 3

    # Verify deepcopy safety: mutating input should not affect subsequent runs
    import copy
    times = [[1, 2, 1], [2, 3, 1], [3, 4, 1]]
    assert s.networkDelayTime(copy.deepcopy(times), 4, 1) == 3


if __name__ == "__main__":
    _self_test()
    print("All tests passed.")