"""
Unit Tests for Breadth-First Search (BFS) Pathfinding.
"""

import unittest
from algorithms.bfs import bfs_search


class TestBFS(unittest.TestCase):
    def setUp(self):
        # 5x5 open corridor grid with a wall barrier
        self.grid = [
            [1, 1, 1, 1, 1, 1, 1],
            [1, 0, 0, 0, 1, 0, 1],
            [1, 0, 1, 0, 1, 0, 1],
            [1, 0, 1, 0, 0, 0, 1],
            [1, 0, 0, 0, 1, 0, 1],
            [1, 1, 1, 1, 1, 1, 1],
        ]

    def test_bfs_finds_shortest_path(self):
        start = (1, 1)
        goal = (1, 5)
        path, explored = bfs_search(self.grid, start, goal)

        self.assertTrue(len(path) > 0)
        self.assertEqual(path[0], start)
        self.assertEqual(path[-1], goal)
        # Optimal shortest distance on this grid is 9 cells (8 steps)
        self.assertEqual(len(path), 9)
        self.assertGreaterEqual(len(explored), len(path))

        # Verify path continuity and walkability
        for i in range(len(path) - 1):
            r1, c1 = path[i]
            r2, c2 = path[i + 1]
            self.assertEqual(self.grid[r2][c2], 0)
            self.assertEqual(abs(r1 - r2) + abs(c1 - c2), 1)

    def test_bfs_unreachable_destination(self):
        # Seal off (1, 5) completely
        walled_grid = [row[:] for row in self.grid]
        walled_grid[2][5] = 1
        path, _ = bfs_search(walled_grid, (1, 1), (1, 5))
        self.assertEqual(path, [])

    def test_bfs_same_start_and_goal(self):
        path, explored = bfs_search(self.grid, (1, 1), (1, 1))
        self.assertEqual(path, [(1, 1)])
        self.assertEqual(explored, [(1, 1)])

    def test_bfs_invalid_wall_start_or_goal(self):
        path, _ = bfs_search(self.grid, (0, 0), (1, 1))
        self.assertEqual(path, [])
        path2, _ = bfs_search(self.grid, (1, 1), (0, 0))
        self.assertEqual(path2, [])


if __name__ == "__main__":
    unittest.main()
