"""
684. Redundant Connection
https://leetcode.com/problems/redundant-connection/

Difficulty: Medium
Topics: graph, union-find, depth-first-search

Approach
--------
Incremental cycle detection. Process edges in order; for each edge (u, v),
check whether v is already reachable from u using only the edges added so far.
If it is, this edge creates a cycle and is the redundant connection. Otherwise,
add it to the graph and continue. DFS is used for reachability, marking nodes
as visited before recursing so each node is explored at most once per edge.

Complexity
---------
Time:  O(n^2) — for each of the n edges a DFS may visit O(n) nodes
Space: O(n) — adjacency list plus visited set per DFS call

Why optimal
------------
The input is guaranteed to be a tree plus one extra edge, so exactly one
redundant edge exists. Incremental DFS finds it in a single pass without
requiring a separate union‑find structure, and the code is concise and
directly expressive of the cycle‑detection logic.

Edge cases
----------
- Single edge: [[1,2]] returns [1,2].
- Linear chain with the back‑edge at the end: [[1,2],[2,3],[3,1]].
- Multiple paths between nodes before the redundant edge appears.

Pitfalls
--------
- Unreachable base case: the `can_reach` function must check `curr == target`
  before marking visited, otherwise a node that is the target is skipped.
- Visited set must be freshly created for each edge (`set()`), not reused
  across edges, otherwise earlier marks incorrectly block later checks.
- Recursion depth: with n ≤ 1000 the default Python limit is sufficient, but
  an iterative approach avoids any risk.

Video
-----

"""

from collections import defaultdict
from typing import List


class Solution:
    def findRedundantConnection(self, edges: List[List[int]]) -> List[int]:
        graph = defaultdict(list)

        def can_reach(curr: int, target: int, vis: set) -> bool:
            if curr == target:
                return True

            vis.add(curr)

            for ne in graph[curr]:
                if ne not in vis and can_reach(ne, target, vis):
                    return True

            return False

        for u, v in edges:
            if can_reach(u, v, set()):
                return [u, v]
            graph[u].append(v)
            graph[v].append(u)

        return []


def _self_test() -> None:
    s = Solution()

    assert s.findRedundantConnection([[1, 2], [1, 3], [2, 3]]) == [2, 3]
    assert s.findRedundantConnection([[1, 2], [2, 3], [3, 4], [1, 4]]) == [1, 4]
    assert s.findRedundantConnection([[1, 2], [2, 3], [3, 1]]) == [3, 1]
    assert s.findRedundantConnection([[1, 2], [2, 3], [3, 4], [4, 1], [1, 5]]) == [4, 1]

    # Large cycle stress: the incremental DFS stays well within Python’s
    # recursion limit for n ≤ 1000, but we verify correctness anyway.
    assert s.findRedundantConnection([
        [1, 2], [2, 3], [3, 4], [4, 5], [5, 6], [6, 1]
    ]) == [6, 1]


if __name__ == "__main__":
    _self_test()