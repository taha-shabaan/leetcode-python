"""
210. Course Schedule II
https://leetcode.com/problems/course-schedule-ii/

Difficulty: Medium
Topics: depth-first-search, breadth-first-search, graph, topological-sort

Approach
--------
Use Kahn's algorithm (BFS-based topological sort) to avoid Python's recursion
limit entirely.

1. Build an adjacency list `adj[preq].append(course)` and an in-degree array.
2. Seed a queue with all courses that have in-degree 0 (no prerequisites).
3. Pop a course, append it to the result, and decrease the in-degree of each
   dependent course. If a dependent's in-degree becomes 0, push it onto the
   queue.
4. If the result length equals `numCourses`, return it; otherwise a cycle exists
   and we return [].

This approach runs in O(V + E) time and O(V + E) space, matching the DFS approach
without any recursion-depth risk.

Complexity
----------
Time:  O(V + E) — each course and each prerequisite edge is processed once.
Space: O(V + E) — adjacency list plus in-degree array and queue of O(V).

Why optimal
-----------
Every prerequisite edge must be inspected at least once to rule out a cycle, so
any correct algorithm needs Ω(V + E) time. Kahn's algorithm touches each vertex
and edge a constant number of times, so the bound is tight. DFS-based topological
sort reaches the same asymptotics.

Edge cases
----------
- No prerequisites: every course has in-degree 0, so the queue starts with all
  of them and the result is [0, 1, ..., n‑1] (or any valid permutation).
- Self‑loop `[c, c]`: a course's own in-degree never drops to 0, so the result
  is [].
- Duplicate prerequisite pairs: they add parallel edges, increasing in-degree
  but are otherwise harmless.
- Disconnected graph: every component's in-degree starts independently; the
  queue naturally handles this.
- A cycle confined to one component makes the entire answer [] because those
  courses' in-degrees never reach 0.
- A long DAG chain: Kahn's algorithm handles it without any recursion limit
  issues.

Pitfalls
--------
- Not initializing in-degrees for courses that appear only as dependents (no
  outgoing prerequisites).
- Using a stack instead of a queue (DFS order) – still correct for cycle
  detection but produces a different topological ordering.
- Forgetting to check if `len(result) == numCourses` after the loop; a cycle
  will leave some courses unprocessed.
- Adding courses to the queue multiple times before their in-degree is properly
  tracked.

Video
-----
(not published yet)
"""

from typing import List
from collections import deque


class Solution:
    def findOrder(self, numCourses: int, prerequisites: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(numCourses)]
        indeg = [0] * numCourses

        for course, preq in prerequisites:
            adj[preq].append(course)
            indeg[course] += 1

        q = deque([c for c in range(numCourses) if indeg[c] == 0])
        order: List[int] = []

        while q:
            course = q.popleft()
            order.append(course)
            for neighbour in adj[course]:
                indeg[neighbour] -= 1
                if indeg[neighbour] == 0:
                    q.append(neighbour)

        return order if len(order) == numCourses else []


class Solution2:
    """Original recursive three‑colour DFS (same method signature as Solution).

    Correct, but the recursion depth equals the longest dependency chain, so a
    chain near `numCourses == 2000` can exceed Python's default recursion limit.
    """

    def findOrder(self, numCourses: int, prerequisites: List[List[int]]) -> List[int]:
        adj = [[] for _ in range(numCourses)]
        color = [0] * numCourses
        order: List[int] = []

        for course, preq in prerequisites:
            adj[preq].append(course)

        UNVISITED, VISITING, DONE = 0, 1, 2

        def dfs(node: int) -> bool:
            color[node] = VISITING
            for neighbour in adj[node]:
                if color[neighbour] == VISITING:
                    return False  # back edge → cycle
                if color[neighbour] == UNVISITED and not dfs(neighbour):
                    return False
            color[node] = DONE
            order.append(node)
            return True

        for course in range(numCourses):
            if color[course] == UNVISITED:
                if not dfs(course):
                    return []
        return order[::-1]


def _self_test() -> None:
    for solver in (Solution(), Solution2()):
        # Normal cases
        assert solver.findOrder(2, [[1, 0]]) == [0, 1]
        assert solver.findOrder(4, [[1, 0], [2, 0], [3, 1], [3, 2]]) in (
            [0, 2, 1, 3],
            [0, 1, 2, 3],
        )
        # Cycle detection
        assert solver.findOrder(2, [[1, 0], [0, 1]]) == []
        assert solver.findOrder(3, [[1, 0], [2, 1], [0, 2]]) == []
        # No prerequisites - any permutation is valid
        assert sorted(solver.findOrder(1, [])) == [0]
        assert sorted(solver.findOrder(3, [])) == [0, 1, 2]
        # Linear chain
        assert solver.findOrder(4, [[1, 0], [2, 1], [3, 2]]) == [0, 1, 2, 3]
        # Self‑loop
        assert solver.findOrder(1, [[0, 0]]) == []
        # Disconnected components without cycle
        result = solver.findOrder(4, [[1, 0], [3, 2]])
        assert sorted(result) == [0, 1, 2, 3]
        # Large cycle
        assert solver.findOrder(5, [[1, 0], [2, 1], [3, 2], [4, 3], [0, 4]]) == []

    # The iterative (Solution) survives a 2000‑course chain; the recursive
    # (Solution2) hits RecursionError.
    n = 2000
    chain = [[i + 1, i] for i in range(n - 1)]
    assert Solution().findOrder(n, chain) == list(range(n))
    assert Solution().findOrder(n, chain + [[0, n - 1]]) == []


if __name__ == "__main__":
    _self_test()
    print("All self-tests passed.")