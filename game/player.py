"""
Human Player Entity with Smooth Grid-Aligned Movement and Wall Collision Detection.
"""

from typing import List, Set, Tuple
from algorithms.bfs import GridPos


class Player:
    """
    Represents the human competitor inside the sci-fi arena.
    Uses continuous float coordinates in grid-cell units (col = x, row = y)
    for responsive, frame-rate independent movement with corner-assist sliding.
    """

    def __init__(self, start_pos: GridPos, speed: float = 5.5):
        self.start_pos: GridPos = start_pos
        # Center of cell (row, col) is at (col + 0.5, row + 0.5)
        self.x: float = start_pos[1] + 0.5
        self.y: float = start_pos[0] + 0.5
        self.speed: float = speed
        self.radius: float = 0.30  # Collision radius in cell units

        self.score: int = 0
        self.cores_collected: int = 0
        self.hazard_hits: int = 0
        self.hazard_cooldown: float = 0.0
        self.trail: List[Tuple[float, float]] = []

    def reset(self, start_pos: GridPos, speed: float) -> None:
        """Reset player state for a new round."""
        self.start_pos = start_pos
        self.x = start_pos[1] + 0.5
        self.y = start_pos[0] + 0.5
        self.speed = speed
        self.score = 0
        self.cores_collected = 0
        self.hazard_hits = 0
        self.hazard_cooldown = 0.0
        self.trail.clear()

    @property
    def grid_pos(self) -> GridPos:
        """Current integer (row, col) cell occupied by player center."""
        return (int(self.y), int(self.x))

    def _can_occupy(self, grid: List[List[int]], nx: float, ny: float) -> bool:
        """
        Check circle-vs-grid-wall collision at candidate position (nx, ny).
        """
        rows = len(grid)
        cols = len(grid[0]) if rows > 0 else 0
        r = self.radius

        # Check the 4 bounding corners of the player's collision box
        corners = [
            (nx - r, ny - r),
            (nx + r, ny - r),
            (nx - r, ny + r),
            (nx + r, ny + r),
        ]
        for cx, cy in corners:
            col = int(cx)
            row = int(cy)
            if not (0 <= row < rows and 0 <= col < cols):
                return False
            if grid[row][col] == 1:
                return False
        return True

    def move(self, grid: List[List[int]], dx: float, dy: float, dt: float) -> None:
        """
        Move player smoothly by input vector (dx, dy) over time step `dt`,
        including gentle corner-alignment assist so turning at intersections feels crisp.
        """
        if self.hazard_cooldown > 0.0:
            self.hazard_cooldown = max(0.0, self.hazard_cooldown - dt)

        if dx == 0.0 and dy == 0.0:
            return

        # Normalize diagonal input
        length = (dx * dx + dy * dy) ** 0.5
        ndx = dx / length
        ndy = dy / length

        step = self.speed * dt

        # Move along X axis with corner-nudge assist
        if ndx != 0.0:
            target_x = self.x + ndx * step
            if self._can_occupy(grid, target_x, self.y):
                self.x = target_x
            else:
                # Corner assist: nudge toward cell center on Y if close to corridor opening
                cell_center_y = int(self.y) + 0.5
                offset_y = cell_center_y - self.y
                if abs(offset_y) < 0.32:
                    nudge_y = self.y + (1 if offset_y > 0 else -1) * min(abs(offset_y), step)
                    if self._can_occupy(grid, self.x, nudge_y):
                        self.y = nudge_y

        # Move along Y axis with corner-nudge assist
        if ndy != 0.0:
            target_y = self.y + ndy * step
            if self._can_occupy(grid, self.x, target_y):
                self.y = target_y
            else:
                cell_center_x = int(self.x) + 0.5
                offset_x = cell_center_x - self.x
                if abs(offset_x) < 0.32:
                    nudge_x = self.x + (1 if offset_x > 0 else -1) * min(abs(offset_x), step)
                    if self._can_occupy(grid, nudge_x, self.y):
                        self.x = nudge_x

        # Record short motion trail
        self.trail.append((self.x, self.y))
        if len(self.trail) > 14:
            self.trail.pop(0)

    def check_hazard_collision(self, active_hazards: Set[GridPos]) -> bool:
        """
        Return True if player steps on an active hazard cell (respecting cooldown).
        """
        if self.hazard_cooldown <= 0.0 and self.grid_pos in active_hazards:
            self.hazard_hits += 1
            self.hazard_cooldown = 1.35
            return True
        return False
