"""
Intelligent AI Opponent combining Deliberative Search (BFS / A*),
Goal-Based Target Selection, and Condition-Action Reflex Control.
"""

from typing import Dict, List, Optional, Set, Tuple

from algorithms.astar import astar_search, manhattan_distance
from algorithms.bfs import GridPos, bfs_search
from algorithms.reflex_agent import ReflexController
from game.settings import DifficultyConfig


class AIAgent:
    """
    Autonomous AI competitor capable of:
    - Stage 1 (Easy): Breadth-First Search (BFS) over shortest unweighted paths.
    - Stage 2 (Medium): A* Search with Manhattan heuristic & smart core targeting.
    - Stage 3 (Hard): Goal-Based & Reflex-Based Hybrid Agent with dynamic A* replanning,
      hazard avoidance, and competitive target prioritization.
    """

    def __init__(self, start_pos: GridPos, difficulty: DifficultyConfig):
        self.start_pos: GridPos = start_pos
        self.difficulty: DifficultyConfig = difficulty

        # Continuous position in cell coordinates (col + 0.5, row + 0.5)
        self.x: float = start_pos[1] + 0.5
        self.y: float = start_pos[0] + 0.5
        self.speed: float = difficulty.ai_speed
        self.radius: float = 0.24

        # Game metrics
        self.score: int = 0
        self.cores_collected: int = 0
        self.hazard_hits: int = 0
        self.hazard_cooldown: float = 0.0

        # AI cognitive & visualization state
        self.current_target: Optional[GridPos] = None
        self.planned_path: List[GridPos] = []
        self.explored_nodes: List[GridPos] = []
        self.active_mode_label: str = difficulty.algorithm_label
        self.last_decision_reason: str = "Initializing AI systems..."
        self.nodes_expanded_total: int = 0
        self.replan_count: int = 0

        self._replan_timer: float = 0.0
        self._last_cell: GridPos = start_pos
        self._stuck_counter: int = 0
        self._stall_timer: float = 0.0
        self.reflex_controller = ReflexController(vision_radius=2)
        self.trail: List[Tuple[float, float]] = []

    def reset(self, start_pos: GridPos, difficulty: DifficultyConfig) -> None:
        """Reset AI state for a new round or difficulty stage."""
        self.start_pos = start_pos
        self.difficulty = difficulty
        self.x = start_pos[1] + 0.5
        self.y = start_pos[0] + 0.5
        self.speed = difficulty.ai_speed
        self.radius = 0.24

        self.score = 0
        self.cores_collected = 0
        self.hazard_hits = 0
        self.hazard_cooldown = 0.0

        self.current_target = None
        self.planned_path = []
        self.explored_nodes = []
        self.active_mode_label = difficulty.algorithm_label
        self.last_decision_reason = "Scanning laboratory topology..."
        self.nodes_expanded_total = 0
        self.replan_count = 0

        self._replan_timer = 0.0
        self._last_cell = start_pos
        self._stuck_counter = 0
        self._stall_timer = 0.0
        self.trail.clear()

    @property
    def grid_pos(self) -> GridPos:
        """Current integer (row, col) cell occupied by AI center."""
        return (int(self.y), int(self.x))

    def select_goal(
        self,
        grid: List[List[int]],
        remaining_cores: List[GridPos],
        exit_pos: GridPos,
        player_pos: Optional[GridPos] = None,
    ) -> GridPos:
        """
        Goal-Based Target Selection with target commitment so the AI never
        oscillates between two equidistant cores.
        """
        if self.cores_collected >= self.difficulty.cores_required or not remaining_cores:
            return exit_pos

        current = self.grid_pos

        # Keep current target core if it still exists unless another core is significantly closer
        current_target_dist: Optional[float] = None
        if self.current_target in remaining_cores:
            cur_path, _ = bfs_search(grid, current, self.current_target)
            if cur_path:
                current_target_dist = float(len(cur_path))

        if not self.difficulty.use_smart_target:
            # Stage 1: Use true BFS path distance instead of misleading straight-line Manhattan distance
            best_core = remaining_cores[0]
            best_dist = float("inf")
            for core in remaining_cores:
                path, _ = bfs_search(grid, current, core)
                dist = float(len(path)) if path else float("inf")
                if dist < best_dist:
                    best_dist = dist
                    best_core = core

            if (
                current_target_dist is not None
                and self.current_target in remaining_cores
                and best_dist >= current_target_dist - 2.0
            ):
                return self.current_target
            return best_core

        # Stage 2 & 3: Evaluate actual shortest-path cost and exit synergy
        best_core = remaining_cores[0]
        best_utility = float("inf")
        current_target_utility: Optional[float] = None

        for core in remaining_cores:
            path_to_core, _ = astar_search(grid, current, core)
            dist_to_core = len(path_to_core) if path_to_core else manhattan_distance(current, core) * 2

            cores_still_needed = self.difficulty.cores_required - self.cores_collected
            exit_bias = 0.0
            if cores_still_needed == 1:
                exit_bias = 0.45 * manhattan_distance(core, exit_pos)

            contest_penalty = 0.0
            if self.difficulty.stage_number >= 3 and player_pos is not None:
                player_dist = manhattan_distance(player_pos, core)
                if player_dist < dist_to_core and player_dist <= 2 and len(remaining_cores) > 1:
                    contest_penalty = 6.0

            utility = dist_to_core + exit_bias + contest_penalty
            if core == self.current_target:
                current_target_utility = utility
            if utility < best_utility:
                best_utility = utility
                best_core = core

        if (
            current_target_utility is not None
            and self.current_target in remaining_cores
            and best_utility >= current_target_utility - 2.0
        ):
            return self.current_target

        return best_core

    def compute_path(
        self,
        grid: List[List[int]],
        target: GridPos,
        active_hazards: Optional[Set[GridPos]] = None,
        hazard_penalties: Optional[Dict[GridPos, float]] = None,
    ) -> Tuple[List[GridPos], List[GridPos]]:
        """
        Execute the active difficulty's pathfinding algorithm (BFS or A*).
        """
        current = self.grid_pos
        algo = self.difficulty.algorithm_key

        if algo == "BFS":
            path, explored = bfs_search(grid, current, target)
            self.active_mode_label = "BFS (Shortest Unweighted Path)"
        elif algo == "ASTAR":
            path, explored = astar_search(grid, current, target)
            self.active_mode_label = "A* Search (Manhattan Heuristic)"
        else:
            # Stage 3: A* with dynamic hazard avoidance & cost penalties
            blocked = set(active_hazards) if active_hazards else set()
            blocked.discard(current)
            blocked.discard(target)
            path, explored = astar_search(
                grid,
                current,
                target,
                blocked_cells=blocked,
                hazard_penalties=hazard_penalties,
            )
            # Fallback without hard-blocked hazards if a hazard sits in a narrow chokepoint
            if not path:
                path, explored = astar_search(
                    grid, current, target, hazard_penalties=hazard_penalties
                )
            self.active_mode_label = "A* + Goal & Reflex Hybrid"

        self.nodes_expanded_total += len(explored)
        self.replan_count += 1
        return path, explored

    def update(
        self,
        grid: List[List[int]],
        remaining_cores: List[GridPos],
        exit_pos: GridPos,
        active_hazards: Set[GridPos],
        hazard_penalties: Dict[GridPos, float],
        player_pos: Optional[GridPos],
        dt: float,
    ) -> None:
        """
        Full perception -> reflex check -> goal evaluation -> path planning -> motion step.
        """
        if self.hazard_cooldown > 0.0:
            self.hazard_cooldown = max(0.0, self.hazard_cooldown - dt)

        current_cell = self.grid_pos

        # Track stall detection
        if current_cell == self._last_cell:
            self._stall_timer += dt
            if self._stall_timer >= 0.45:
                self._stuck_counter += 1
                self._stall_timer = 0.0
        else:
            self._last_cell = current_cell
            self._stuck_counter = 0
            self._stall_timer = 0.0

        # 1. Reflex Layer (enabled in Stage 3 / Hard mode)
        reflex_next: Optional[GridPos] = None
        if self.difficulty.use_reflex:
            reflex = self.reflex_controller.evaluate(
                grid=grid,
                ai_pos=current_cell,
                active_hazards=active_hazards,
                remaining_cores=remaining_cores,
                exit_pos=exit_pos,
                cores_needed=self.difficulty.cores_required,
                cores_collected=self.cores_collected,
                stuck_counter=self._stuck_counter,
            )
            if reflex.triggered and reflex.next_cell is not None:
                reflex_next = reflex.next_cell
                if not self.planned_path or self.planned_path[0] != reflex.next_cell:
                    cx = current_cell[1] + 0.5
                    cy = current_cell[0] + 0.5
                    if abs(self.x - cx) < 0.22 and abs(self.y - cy) < 0.22:
                        self.planned_path = [reflex.next_cell]
                    else:
                        self.planned_path = [current_cell, reflex.next_cell]
                self.last_decision_reason = reflex.reason

        # 2. Goal-Based Deliberative Layer (if reflex did not override)
        if reflex_next is None:
            self._replan_timer -= dt
            desired_target = self.select_goal(grid, remaining_cores, exit_pos, player_pos)

            need_replan = (
                desired_target != self.current_target
                or (
                    self._replan_timer <= 0.0
                    and current_cell != self.current_target
                )
                or (
                    not self.planned_path
                    and self._replan_timer <= 0.0
                )
                or (
                    self.difficulty.stage_number >= 3
                    and any(cell in active_hazards for cell in self.planned_path[1:4])
                )
            )

            if need_replan:
                self.current_target = desired_target
                path, explored = self.compute_path(
                    grid,
                    desired_target,
                    active_hazards=active_hazards if self.difficulty.stage_number >= 3 else None,
                    hazard_penalties=hazard_penalties if self.difficulty.stage_number >= 3 else None,
                )
                if len(path) > 1 and path[0] == current_cell:
                    path = path[1:]
                elif len(path) == 1 and path[0] == current_cell and current_cell != desired_target:
                    path = [desired_target]
                self.planned_path = path
                self.explored_nodes = explored
                self._replan_timer = max(0.35, self.difficulty.ai_replan_interval)
                target_type = "EXIT PORTAL" if desired_target == exit_pos else f"CORE {desired_target}"
                self.last_decision_reason = f"Goal: {target_type} | Path len: {len(path)}"

        # 3. Follow planned path smoothly cell-by-cell
        self._follow_path(grid, dt)

    def _follow_path(self, grid: List[List[int]], dt: float) -> None:
        """Steer AI smoothly toward the next waypoint in `self.planned_path`."""
        if not self.planned_path:
            return

        current_cell = self.grid_pos

        # Trim waypoints already reached
        while len(self.planned_path) > 1 and self.planned_path[0] == current_cell:
            # Only pop if close enough to center of current_cell so we don't cut corners into walls
            cx = current_cell[1] + 0.5
            cy = current_cell[0] + 0.5
            if abs(self.x - cx) < 0.18 and abs(self.y - cy) < 0.18:
                self.planned_path.pop(0)
            else:
                break

        next_cell = self.planned_path[0]
        target_x = next_cell[1] + 0.5
        target_y = next_cell[0] + 0.5

        dx = target_x - self.x
        dy = target_y - self.y
        dist = (dx * dx + dy * dy) ** 0.5

        if dist < 1e-4:
            return

        step = min(dist, self.speed * dt)
        nx = self.x + (dx / dist) * step
        ny = self.y + (dy / dist) * step

        # Safety wall check with axis sliding & gentle centering fallback
        if self._can_occupy(grid, nx, ny):
            self.x = nx
            self.y = ny
        elif self._can_occupy(grid, nx, self.y):
            self.x = nx
        elif self._can_occupy(grid, self.x, ny):
            self.y = ny
        else:
            cx = current_cell[1] + 0.5
            cy = current_cell[0] + 0.5
            self.x += (cx - self.x) * min(1.0, 10.0 * dt)
            self.y += (cy - self.y) * min(1.0, 10.0 * dt)

        self.trail.append((self.x, self.y))
        if len(self.trail) > 14:
            self.trail.pop(0)

    def _can_occupy(self, grid: List[List[int]], nx: float, ny: float) -> bool:
        """Verify AI bounding box does not overlap walls."""
        rows = len(grid)
        cols = len(grid[0]) if rows > 0 else 0
        r = self.radius
        for cx, cy in (
            (nx - r, ny - r),
            (nx + r, ny - r),
            (nx - r, ny + r),
            (nx + r, ny + r),
        ):
            col = int(cx)
            row = int(cy)
            if not (0 <= row < rows and 0 <= col < cols) or grid[row][col] == 1:
                return False
        return True

    def check_hazard_collision(self, active_hazards: Set[GridPos]) -> bool:
        """Return True if AI touches an active laser hazard."""
        if self.hazard_cooldown <= 0.0 and self.grid_pos in active_hazards:
            self.hazard_hits += 1
            self.hazard_cooldown = 1.35
            return True
        return False