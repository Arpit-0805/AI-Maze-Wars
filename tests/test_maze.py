"""
Unit Tests for Procedural Maze Generation and Solvability Guarantees.
"""

import unittest
from game.maze import Maze
from algorithms.bfs import bfs_search


class TestMazeGeneration(unittest.TestCase):
    def test_multiple_random_mazes_are_solvable(self):
        """Generate 25 random mazes across sizes and verify all are solvable."""
        configs = [(11, 13, 3, 1), (15, 19, 4, 2), (21, 27, 6, 5)]
        for idx in range(25):
            rows, cols, cores, hazards = configs[idx % len(configs)]
            maze = Maze(rows=rows, cols=cols, total_cores=cores, hazard_count=hazards, seed=100 + idx)

            self.assertTrue(maze.validate_solvability())
            self.assertEqual(len(maze.energy_cores), cores)

            # Verify player and AI starts are on floor cells and distinct
            self.assertNotEqual(maze.player_start, maze.ai_start)
            self.assertEqual(maze.grid[maze.player_start[0]][maze.player_start[1]], 0)
            self.assertEqual(maze.grid[maze.ai_start[0]][maze.ai_start[1]], 0)
            self.assertEqual(maze.grid[maze.exit_pos[0]][maze.exit_pos[1]], 0)

            # Verify exit and all cores are not overlapping
            occupied = {maze.player_start, maze.ai_start, maze.exit_pos}
            for core in maze.energy_cores:
                self.assertEqual(maze.grid[core[0]][core[1]], 0)
                self.assertNotIn(core, occupied)
                occupied.add(core)

            # Verify shortest paths exist
            p_path, _ = bfs_search(maze.grid, maze.player_start, maze.exit_pos)
            a_path, _ = bfs_search(maze.grid, maze.ai_start, maze.exit_pos)
            self.assertGreater(len(p_path), 1)
            self.assertGreater(len(a_path), 1)

    def test_hazard_cycle_updates_cleanly(self):
        maze = Maze(rows=15, cols=19, total_cores=4, hazard_count=3, seed=42)
        self.assertEqual(len(maze.active_hazards), 0)
        # Advance into active phase (> 2.1s of 3.2s period)
        maze.update_hazards(2.5)
        self.assertEqual(len(maze.active_hazards), len(maze.hazard_nodes))
        # Advance past period back to inactive
        maze.update_hazards(1.0)
        self.assertEqual(len(maze.active_hazards), 0)


if __name__ == "__main__":
    unittest.main()
