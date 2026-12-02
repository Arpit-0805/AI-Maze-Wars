"""
Unit & Integration Tests for Goal-Based AI, Reflex Agent, Player Collisions,
and Full Headless Simulation Rounds.
"""

import unittest
from algorithms.reflex_agent import ReflexController
from game.ai_agent import AIAgent
from game.game_manager import GameManager
from game.maze import Maze
from game.player import Player
from game.settings import DIFFICULTIES, STATE_RESULTS


class TestAIAgentAndGameLogic(unittest.TestCase):
    def test_reflex_hazard_evasion(self):
        grid = [
            [1, 1, 1, 1, 1],
            [1, 0, 0, 0, 1],
            [1, 0, 0, 0, 1],
            [1, 1, 1, 1, 1],
        ]
        reflex = ReflexController(vision_radius=2)
        decision = reflex.evaluate(
            grid=grid,
            ai_pos=(1, 2),
            active_hazards={(1, 2)},
            remaining_cores=[(2, 3)],
            exit_pos=(2, 3),
            cores_needed=1,
            cores_collected=0,
        )
        self.assertTrue(decision.triggered)
        self.assertIsNotNone(decision.next_cell)
        self.assertNotEqual(decision.next_cell, (1, 2))

    def test_reflex_opportunistic_adjacent_core_pickup(self):
        grid = [
            [1, 1, 1, 1, 1],
            [1, 0, 0, 0, 1],
            [1, 0, 0, 0, 1],
            [1, 1, 1, 1, 1],
        ]
        reflex = ReflexController(vision_radius=2)
        decision = reflex.evaluate(
            grid=grid,
            ai_pos=(1, 1),
            active_hazards=set(),
            remaining_cores=[(1, 2), (2, 3)],
            exit_pos=(2, 3),
            cores_needed=2,
            cores_collected=0,
        )
        self.assertTrue(decision.triggered)
        self.assertEqual(decision.next_cell, (1, 2))

    def test_player_and_ai_cannot_walk_through_walls(self):
        maze = Maze(rows=15, cols=19, total_cores=4, hazard_count=0, seed=12)
        player = Player(maze.player_start, speed=6.0)

        # Attempt to push player aggressively in every cardinal direction for 2 seconds
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            for _ in range(40):
                player.move(maze.grid, dx, dy, 0.05)
                r, c = player.grid_pos
                self.assertEqual(maze.grid[r][c], 0)

    def test_ai_completes_mission_in_headless_simulation(self):
        """Verify AI autonomously collects required cores and reaches exit across all stages."""
        for stage in (1, 2, 3):
            gm = GameManager(headless=True)
            gm.set_stage(stage)
            gm.start_new_round(seed=2026 + stage)

            # Simulate up to 60 seconds at 20 FPS
            steps = 0
            while gm.state != STATE_RESULTS and steps < 1200:
                gm.update(dt=0.05, move_dx=0.0, move_dy=0.0)
                r, c = gm.ai_agent.grid_pos
                self.assertEqual(gm.maze.grid[r][c], 0)
                steps += 1

            self.assertEqual(gm.state, STATE_RESULTS)
            self.assertGreaterEqual(gm.ai_agent.cores_collected, gm.difficulty.cores_required)
            self.assertEqual(gm.ai_agent.grid_pos, gm.maze.exit_pos)


if __name__ == "__main__":
    unittest.main()
