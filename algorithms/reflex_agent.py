"""
Reflex-Based Agent Module.

Implements Condition-Action (If-Then) rules for immediate tactical responses:
1. Immediate Hazard Avoidance: Steps away from active laser/EMP hazards.
2. Opportunistic Core Grab: Immediately diverts toward an uncollected energy core
   within line-of-sight or 1-2 steps away.
3. Deadlock / Stuck Recovery: Detects oscillation or collision stalls and selects
   a valid safe neighbor.
"""

from dataclasses import dataclass
from typing import List, Optional, Set, Tuple

from .bfs import GridPos, get_valid_neighbors
from .astar import manhattan_distance


@dataclass
class ReflexDecision:
    """Represents an immediate reflex override action."""
    triggered: bool
    next_cell: Optional[GridPos]
    reason: str


class ReflexController:
    """
    Evaluates immediate perceptual inputs around the AI agent using
    condition-action rules before falling back to deliberative planning.
    """

    def __init__(self, vision_radius: int = 2):
        self.vision_radius = vision_radius

    def has_clear_line_of_sight(
        self, grid: List[List[int]], a: GridPos, b: GridPos
    ) -> bool:
        """Return True if `a` and `b` share a row or column with no walls between."""
        if a[0] == b[0]:
            r = a[0]
            c1, c2 = sorted((a[1], b[1]))
            return all(grid[r][c] == 0 for c in range(c1, c2 + 1))
        if a[1] == b[1]:
            c = a[1]
            r1, r2 = sorted((a[0], b[0]))
            return all(grid[r][c] == 0 for r in range(r1, r2 + 1))
        return False

    def evaluate(
        self,
        grid: List[List[int]],
        ai_pos: GridPos,
        active_hazards: Set[GridPos],
        remaining_cores: List[GridPos],
        exit_pos: GridPos,
        cores_needed: int,
        cores_collected: int,
        stuck_counter: int = 0,
    ) -> ReflexDecision:
        """
        Evaluate reflex condition-action rules in priority order.

        Priority 1: Escape if standing on or about to enter an active hazard.
        Priority 2: Step onto exit immediately if core quota is met and exit is adjacent.
        Priority 3: Grab an immediately adjacent or close visible energy core.
        Priority 4: Break out of local stall/deadlock if stuck_counter exceeds threshold.
        """
        neighbors = get_valid_neighbors(grid, ai_pos)
        safe_neighbors = [n for n in neighbors if n not in active_hazards]

        # Rule 1: Hazard Evasion Reflex
        if ai_pos in active_hazards and safe_neighbors:
            # Prefer a safe neighbor closer to exit or remaining cores
            target_ref = (
                exit_pos
                if cores_collected >= cores_needed or not remaining_cores
                else min(remaining_cores, key=lambda c: manhattan_distance(ai_pos, c))
            )
            best_escape = min(safe_neighbors, key=lambda n: manhattan_distance(n, target_ref))
            return ReflexDecision(
                triggered=True,
                next_cell=best_escape,
                reason="REFLEX: Evading active hazard tile",
            )

        # Rule 2: Immediate Exit Reflex when mission objective is satisfied
        if cores_collected >= cores_needed and exit_pos in safe_neighbors:
            return ReflexDecision(
                triggered=True,
                next_cell=exit_pos,
                reason="REFLEX: Exit adjacent & quota met",
            )

        # Rule 3: Opportunistic Energy Core Grab (adjacent or within sight radius)
        if remaining_cores:
            # 3a. Directly adjacent core
            for core in remaining_cores:
                if core in safe_neighbors:
                    return ReflexDecision(
                        triggered=True,
                        next_cell=core,
                        reason="REFLEX: Adjacent core collected",
                    )

            # 3b. Line-of-sight core within vision radius (step 1 tile toward it)
            visible_cores = [
                c
                for c in remaining_cores
                if manhattan_distance(ai_pos, c) <= self.vision_radius
                and self.has_clear_line_of_sight(grid, ai_pos, c)
            ]
            if visible_cores and safe_neighbors:
                nearest_core = min(visible_cores, key=lambda c: manhattan_distance(ai_pos, c))
                best_step = min(
                    safe_neighbors, key=lambda n: manhattan_distance(n, nearest_core)
                )
                if manhattan_distance(best_step, nearest_core) < manhattan_distance(
                    ai_pos, nearest_core
                ):
                    return ReflexDecision(
                        triggered=True,
                        next_cell=best_step,
                        reason="REFLEX: Opportunistic visible core pursuit",
                    )

        # Rule 4: Anti-Stall Reflex
        if stuck_counter >= 3 and safe_neighbors:
            return ReflexDecision(
                triggered=True,
                next_cell=safe_neighbors[0],
                reason="REFLEX: Stall recovery maneuver",
            )

        return ReflexDecision(triggered=False, next_cell=None, reason="DELIBERATIVE")
