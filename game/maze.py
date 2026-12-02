"""
Procedural Sci-Fi Maze Generator and Environment State.

Uses Recursive Backtracking (randomized depth-first carving) on an odd-dimensioned
grid, then adds controlled tactical loops so human and AI competitors can outmaneuver
each other without dead-end lockouts. Validates reachability of all energy cores
and the exit portal using BFS.
"""

import random
from typing import Dict, List, Optional, Set, Tuple

from algorithms.bfs import GridPos, bfs_search


class Maze:
    """
    Represents the 2D grid laboratory arena.
    Cell values:
        0 -> Walkable laboratory floor
        1 -> Reinforced containment wall
    """

    def __init__(
        self,
        rows: int = 15,
        cols: int = 19,
        total_cores: int = 4,
        hazard_count: int = 2,
        seed: Optional[int] = None,
    ):
        # Enforce odd dimensions >= 7 for clean wall/corridor carving
        self.rows = rows if rows % 2 == 1 else rows + 1
        self.cols = cols if cols % 2 == 1 else cols + 1
        self.rows = max(7, self.rows)
        self.cols = max(7, self.cols)

        self.total_cores = total_cores
        self.hazard_count = hazard_count
        self.rng = random.Random(seed)

        self.grid: List[List[int]] = []
        self.player_start: GridPos = (1, 1)
        self.ai_start: GridPos = (self.rows - 2, 1)
        self.exit_pos: GridPos = (self.rows // 2, self.cols - 2)
        self.energy_cores: List[GridPos] = []
        self.hazard_nodes: List[GridPos] = []
        self.active_hazards: Set[GridPos] = set()
        self.hazard_timer: float = 0.0
        self.hazard_cycle_period: float = 3.2  # Seconds per pulse cycle

        self.generate_valid_maze()

    def generate_valid_maze(self, max_attempts: int = 25) -> None:
        """
        Generate a solvable maze and place spawns, exit, cores, and hazards.
        Retries automatically if any validation constraint fails.
        """
        for _ in range(max_attempts):
            self._carve_recursive_backtracker()
            self._add_tactical_loops(loop_factor=0.10)
            self._place_entities()
            if self.validate_solvability():
                return

        raise RuntimeError("Failed to generate a valid solvable maze after max attempts.")

    def _carve_recursive_backtracker(self) -> None:
        """Carve passages using iterative Recursive Backtracking (DFS)."""
        self.grid = [[1 for _ in range(self.cols)] for _ in range(self.rows)]

        start_r, start_c = 1, 1
        self.grid[start_r][start_c] = 0
        stack: List[GridPos] = [(start_r, start_c)]

        while stack:
            r, c = stack[-1]
            unvisited_neighbors: List[Tuple[GridPos, GridPos]] = []

            for dr, dc in ((-2, 0), (0, 2), (2, 0), (0, -2)):
                nr, nc = r + dr, c + dc
                if 1 <= nr < self.rows - 1 and 1 <= nc < self.cols - 1:
                    if self.grid[nr][nc] == 1:
                        wall_pos = (r + dr // 2, c + dc // 2)
                        unvisited_neighbors.append(((nr, nc), wall_pos))

            if unvisited_neighbors:
                (next_r, next_c), (wall_r, wall_c) = self.rng.choice(unvisited_neighbors)
                self.grid[wall_r][wall_c] = 0
                self.grid[next_r][next_c] = 0
                stack.append((next_r, next_c))
            else:
                stack.pop()

    def _add_tactical_loops(self, loop_factor: float = 0.10) -> None:
        """
        Remove a small percentage of interior walls between parallel corridors
        to create multiple strategic routes for A* vs BFS comparison.
        """
        removable_walls: List[GridPos] = []
        for r in range(2, self.rows - 2):
            for c in range(2, self.cols - 2):
                if self.grid[r][c] == 1:
                    # Horizontal bridge between two open cells
                    if self.grid[r][c - 1] == 0 and self.grid[r][c + 1] == 0 and (
                        self.grid[r - 1][c] == 1 and self.grid[r + 1][c] == 1
                    ):
                        removable_walls.append((r, c))
                    # Vertical bridge between two open cells
                    elif self.grid[r - 1][c] == 0 and self.grid[r + 1][c] == 0 and (
                        self.grid[r][c - 1] == 1 and self.grid[r][c + 1] == 1
                    ):
                        removable_walls.append((r, c))

        num_to_open = int(len(removable_walls) * loop_factor)
        for wr, wc in self.rng.sample(removable_walls, min(num_to_open, len(removable_walls))):
            self.grid[wr][wc] = 0

    def _get_open_cells(self) -> List[GridPos]:
        """Return all walkable floor coordinates."""
        return [
            (r, c)
            for r in range(1, self.rows - 1)
            for c in range(1, self.cols - 1)
            if self.grid[r][c] == 0
        ]

    def _place_entities(self) -> None:
        """
        Place player start, AI start, exit portal, energy cores, and pulsing
        laser hazards cleanly on walkable floor cells without overlap.
        """
        open_cells = self._get_open_cells()
        open_set = set(open_cells)

        # Player starts top-left corner area
        self.player_start = min(open_cells, key=lambda p: p[0] + p[1])

        # AI starts bottom-left corner area (fair equal-ish distance to right-side exit)
        self.ai_start = min(
            [p for p in open_cells if p != self.player_start],
            key=lambda p: (self.rows - 1 - p[0]) + p[1],
        )

        # Exit is placed near the right-center edge for balanced racing
        target_exit = (self.rows // 2, self.cols - 2)
        candidates_for_exit = [
            p for p in open_cells if p not in (self.player_start, self.ai_start)
        ]
        self.exit_pos = min(
            candidates_for_exit,
            key=lambda p: abs(p[0] - target_exit[0]) + abs(p[1] - target_exit[1]) * 1.5,
        )

        reserved: Set[GridPos] = {self.player_start, self.ai_start, self.exit_pos}

        # Spread energy cores across distinct regions of the maze
        available_for_cores = [p for p in open_cells if p not in reserved]
        self.rng.shuffle(available_for_cores)

        selected_cores: List[GridPos] = []
        min_spacing = max(2, (self.rows + self.cols) // (self.total_cores + 2))

        for candidate in available_for_cores:
            if len(selected_cores) >= self.total_cores:
                break
            if all(
                abs(candidate[0] - c[0]) + abs(candidate[1] - c[1]) >= min_spacing
                for c in selected_cores
            ):
                selected_cores.append(candidate)

        # Fallback if spacing constraint was too strict
        if len(selected_cores) < self.total_cores:
            for candidate in available_for_cores:
                if candidate not in selected_cores:
                    selected_cores.append(candidate)
                if len(selected_cores) >= self.total_cores:
                    break

        self.energy_cores = selected_cores
        reserved.update(self.energy_cores)

        # Place pulsing laser hazards on corridors (never on spawns, cores, or exit)
        available_for_hazards = [
            p
            for p in open_cells
            if p not in reserved
            and abs(p[0] - self.player_start[0]) + abs(p[1] - self.player_start[1]) > 2
            and abs(p[0] - self.ai_start[0]) + abs(p[1] - self.ai_start[1]) > 2
        ]
        self.rng.shuffle(available_for_hazards)
        self.hazard_nodes = available_for_hazards[: self.hazard_count]
        self.active_hazards = set()
        self.hazard_timer = 0.0

    def validate_solvability(self) -> bool:
        """
        Verify using BFS that:
        1. All spawns, exit, and energy cores are inside bounds and on walkable cells.
        2. Player and AI can both reach every energy core and the exit portal.
        """
        critical_points = [self.player_start, self.ai_start, self.exit_pos] + self.energy_cores
        for r, c in critical_points:
            if not (0 <= r < self.rows and 0 <= c < self.cols):
                return False
            if self.grid[r][c] != 0:
                return False

        # Verify reachability from player_start and ai_start to exit and all cores
        targets = [self.exit_pos] + self.energy_cores
        for start_pos in (self.player_start, self.ai_start):
            for target in targets:
                path, _ = bfs_search(self.grid, start_pos, target)
                if not path:
                    return False

        return True

    def is_walkable(self, row: int, col: int) -> bool:
        """Check whether a grid cell is within bounds and not a wall."""
        return 0 <= row < self.rows and 0 <= col < self.cols and self.grid[row][col] == 0

    def update_hazards(self, dt: float) -> None:
        """
        Update periodic plasma/laser floor nodes.
        Hazards cycle between warning/inactive and active states so they add
        tactical depth without ever permanently blocking maze solvability.
        """
        self.hazard_timer = (self.hazard_timer + dt) % self.hazard_cycle_period
        # Active during the last 1.1 seconds of each 3.2-second cycle
        if self.hazard_timer >= (self.hazard_cycle_period - 1.1):
            self.active_hazards = set(self.hazard_nodes)
        else:
            self.active_hazards = set()

    def get_hazard_warning_ratio(self) -> float:
        """Return 0.0..1.0 indicating how close hazards are to firing."""
        inactive_duration = self.hazard_cycle_period - 1.1
        if self.hazard_timer >= inactive_duration:
            return 1.0
        return self.hazard_timer / max(0.01, inactive_duration)

    def get_hazard_penalties(self) -> Dict[GridPos, float]:
        """Return traversal cost penalties for A* heuristic planning."""
        penalties: Dict[GridPos, float] = {}
        warning = self.get_hazard_warning_ratio()
        for pos in self.hazard_nodes:
            if pos in self.active_hazards:
                penalties[pos] = 14.0
            elif warning > 0.65:
                penalties[pos] = 6.0
            else:
                penalties[pos] = 1.5
        return penalties
