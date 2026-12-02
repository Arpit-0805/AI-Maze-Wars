"""
A* (A-Star) Heuristic Pathfinding Algorithm.

Used in Stage 2 (Medium) and Stage 3 (Hard) difficulties.
Combines exact path cost g(n) from the start node with an admissible
Manhattan distance heuristic h(n) to the goal: f(n) = g(n) + h(n).
"""

import heapq
from typing import Dict, List, Optional, Set, Tuple

from .bfs import GridPos, get_valid_neighbors


def manhattan_distance(a: GridPos, b: GridPos) -> int:
    """Calculate Manhattan (L1) distance between two grid coordinates."""
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def astar_search(
    grid: List[List[int]],
    start: GridPos,
    goal: GridPos,
    blocked_cells: Optional[Set[GridPos]] = None,
    hazard_penalties: Optional[Dict[GridPos, float]] = None,
) -> Tuple[List[GridPos], List[GridPos]]:
    """
    Perform A* Search from `start` to `goal` using a binary min-heap priority queue.

    Args:
        grid: 2D list where 0 is walkable and 1 is a wall.
        start: Starting (row, col) coordinate.
        goal: Target (row, col) coordinate.
        blocked_cells: Optional set of cells treated as impassable.
        hazard_penalties: Optional dict mapping (row, col) -> extra traversal cost
                          (e.g., laser pulse zones or proximity to human player).

    Returns:
        (path, explored_order):
            path: Optimal list of (row, col) cells from start to goal inclusive.
                  Empty list if unreachable.
            explored_order: Ordered list of expanded nodes for AI visualization.
    """
    if not grid or not grid[0]:
        return [], []

    rows, cols = len(grid), len(grid[0])
    blocked = blocked_cells or set()
    penalties = hazard_penalties or {}

    sr, sc = start
    gr, gc = goal

    if not (0 <= sr < rows and 0 <= sc < cols and 0 <= gr < rows and 0 <= gc < cols):
        return [], []
    if grid[sr][sc] == 1 or grid[gr][gc] == 1:
        return [], []
    if start in blocked or goal in blocked:
        return [], []

    if start == goal:
        return [start], [start]

    # Priority queue items: (f_score, tie_breaker, g_score, position)
    counter = 0
    open_heap: List[Tuple[float, int, float, GridPos]] = []
    start_h = float(manhattan_distance(start, goal))
    heapq.heappush(open_heap, (start_h, counter, 0.0, start))

    g_scores: Dict[GridPos, float] = {start: 0.0}
    parent: Dict[GridPos, Optional[GridPos]] = {start: None}
    closed_set: Set[GridPos] = set()
    explored_order: List[GridPos] = []

    while open_heap:
        _, _, current_g, current = heapq.heappop(open_heap)

        if current in closed_set:
            continue

        closed_set.add(current)
        explored_order.append(current)

        if current == goal:
            path: List[GridPos] = []
            node: Optional[GridPos] = goal
            while node is not None:
                path.append(node)
                node = parent[node]
            path.reverse()
            return path, explored_order

        for neighbor in get_valid_neighbors(grid, current):
            if neighbor in closed_set or neighbor in blocked:
                continue

            step_cost = 1.0 + penalties.get(neighbor, 0.0)
            tentative_g = current_g + step_cost

            if tentative_g < g_scores.get(neighbor, float("inf")):
                g_scores[neighbor] = tentative_g
                parent[neighbor] = current
                counter += 1
                f_score = tentative_g + manhattan_distance(neighbor, goal)
                heapq.heappush(open_heap, (f_score, counter, tentative_g, neighbor))

    return [], explored_order
