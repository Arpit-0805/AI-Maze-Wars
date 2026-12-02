"""
Unit Tests for A* Search and Manhattan Heuristic.
"""

import unittest
from algorithms.astar import astar_search, manhattan_distance
from algorithms.bfs import bfs_search
from game.maze import Maze


class TestAStar(unittest.TestCase):
    def test_manhattan_distance(self):
        self.assertEqual(manhattan_distance((1, 2), (4, 6)), 7)
        self.assertEqual(manhattan_distance((3, 3), (3, 3)), 0)

    def test_astar_matches_bfs_optimal_length_with_fewer_or_equal_nodes(self):
        maze = Maze(rows=19, cols=23, total_cores=4, hazard_count=2, seed=77)
        bfs_path, bfs_exp = bfs_search(maze.grid, maze.player_start, maze.exit_pos)
        astar_path, astar_exp = astar_search(maze.grid, maze.player_start, maze.exit_pos)

        self.assertEqual(len(astar_path), len(bfs_path))
        self.assertEqual(astar_path[0], maze.player_start)
        self.assertEqual(astar_path[-1], maze.exit_pos)
        self.assertLessEqual(len(astar_exp), len(bfs_exp))

    def test_astar_unreachable_destination(self):
        grid = [
            [1, 1, 1, 1, 1],
            [1, 0, 1, 0, 1],
            [1, 0, 1, 0, 1],
            [1, 1, 1, 1, 1],
        ]
        path, _ = astar_search(grid, (1, 1), (1, 3))
        self.assertEqual(path, [])

    def test_astar_respects_hazard_penalties(self):
        # Two equal-length routes: top row has a heavy penalty, bottom row is clear
        grid = [
            [1, 1, 1, 1, 1, 1],
            [1, 0, 0, 0, 0, 1],
            [1, 0, 1, 1, 0, 1],
            [1, 0, 0, 0, 0, 1],
            [1, 1, 1, 1, 1, 1],
        ]
        penalties = {(1, 2): 25.0, (1, 3): 25.0}
        path, _ = astar_search(grid, (2, 1), (2, 4), hazard_penalties=penalties)
        self.assertNotIn((1, 2), path)
        self.assertIn((3, 2), path)


if __name__ == "__main__":
    unittest.main()
