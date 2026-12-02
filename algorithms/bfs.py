"""
Breadth-First Search (BFS) Pathfinding Algorithm.

Used in Stage 1 (Easy Difficulty) as an uninformed baseline search strategy.
Guarantees the shortest path in an unweighted grid maze by exploring nodes
layer-by-layer using a FIFO queue.
"""

from collections import deque
from typing import Dict, List, Optional, Set, Tuple

GridPos = Tuple[int, int]  # (row, col)


def get_valid_neighbors(grid: List[List[int]], pos: GridPos) -> List[GridPos]:
    """
    Return passable orthogonal neighbors (Up, Down, Left, Right) for a grid cell.
    Grid convention: 0 = walkable floor, 1 = wall.
    """
    rows = len(grid)
    cols = len(grid[0]) if rows > 0 else 0
    r, c = pos
    neighbors: List[GridPos] = []

    # Orthogonal directions: Up, Right, Down, Left
    for dr, dc in ((-1, 0), (0, 1), (1, 0), (0, -1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] == 0:
            neighbors.append((nr, nc))
    return neighbors


def bfs_search(
    grid: List[List[int]],
    start: GridPos,
    goal: GridPos,
    blocked_cells: Optional[Set[GridPos]] = None,
) -> Tuple[List[GridPos], List[GridPos]]:
    """
    Perform Breadth-First Search from `start` to `goal`.

    Args:
        grid: 2D list where 0 is walkable and 1 is a wall.
        start: Starting (row, col) coordinate.
        goal: Target (row, col) coordinate.
        blocked_cells: Optional set of dynamically hazardous/blocked coordinates.

    Returns:
        (path, explored_order):
            path: List of (row, col) tuples from start to goal inclusive.
                  Empty list if no valid path exists.
            explored_order: Ordered list of visited cells for AI visualization.
    """
    if not grid or not grid[0]:
        return [], []

    rows, cols = len(grid), len(grid[0])
    blocked = blocked_cells or set()

    sr, sc = start
    gr, gc = goal

    # Boundary and wall validation
    if not (0 <= sr < rows and 0 <= sc < cols and 0 <= gr < rows and 0 <= gc < cols):
        return [], []
    if grid[sr][sc] == 1 or grid[gr][gc] == 1:
        return [], []
    if start in blocked or goal in blocked:
        return [], []

    if start == goal:
        return [start], [start]

    queue: deque[GridPos] = deque([start])
    visited: Set[GridPos] = {start}
    parent: Dict[GridPos, Optional[GridPos]] = {start: None}
    explored_order: List[GridPos] = []

    while queue:
        current = queue.popleft()
        explored_order.append(current)

        if current == goal:
            # Reconstruct path
            path: List[GridPos] = []
            node: Optional[GridPos] = goal
            while node is not None:
                path.append(node)
                node = parent[node]
            path.reverse()
            return path, explored_order

        for neighbor in get_valid_neighbors(grid, current):
            if neighbor not in visited and neighbor not in blocked:
                visited.add(neighbor)
                parent[neighbor] = current
                queue.append(neighbor)

    return [], explored_order
