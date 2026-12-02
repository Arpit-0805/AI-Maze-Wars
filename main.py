"""
AI MAZE WARS – THE INTELLIGENT ARENA
Entry point for the 2D Sci-Fi AI Pathfinding & Intelligent Agent Game.

Usage:
    python main.py                  # Launch interactive Pygame arena
    python main.py --benchmark      # Run BFS vs A* benchmark & plot chart (Matplotlib)
"""

import argparse
import sys
import time
from typing import List


def run_benchmark() -> None:
    """
    Compare BFS vs A* Search performance across multiple randomly generated mazes
    using NumPy and Matplotlib (great for college AI project demonstrations).
    """
    import numpy as np
    from algorithms.astar import astar_search
    from algorithms.bfs import bfs_search
    from game.maze import Maze

    print("Running AI Pathfinding Benchmark (BFS vs A*) across 20 random mazes...")
    bfs_nodes: List[int] = []
    astar_nodes: List[int] = []
    bfs_times_ms: List[float] = []
    astar_times_ms: List[float] = []

    for seed in range(20):
        maze = Maze(rows=21, cols=27, total_cores=5, hazard_count=4, seed=seed)
        start = maze.player_start
        goal = maze.exit_pos

        t0 = time.perf_counter()
        bfs_path, bfs_exp = bfs_search(maze.grid, start, goal)
        t1 = time.perf_counter()

        t2 = time.perf_counter()
        astar_path, astar_exp = astar_search(maze.grid, start, goal)
        t3 = time.perf_counter()

        assert len(bfs_path) == len(astar_path) and len(bfs_path) > 0
        bfs_nodes.append(len(bfs_exp))
        astar_nodes.append(len(astar_exp))
        bfs_times_ms.append((t1 - t0) * 1000.0)
        astar_times_ms.append((t3 - t2) * 1000.0)

    avg_bfs = float(np.mean(bfs_nodes))
    avg_astar = float(np.mean(astar_nodes))
    reduction = (1.0 - avg_astar / max(1.0, avg_bfs)) * 100.0

    print(f"Average Nodes Expanded -> BFS: {avg_bfs:.1f} | A*: {avg_astar:.1f} ({reduction:.1f}% fewer nodes)")
    print(f"Average Search Time    -> BFS: {np.mean(bfs_times_ms):.3f} ms | A*: {np.mean(astar_times_ms):.3f} ms")

    try:
        import matplotlib.pyplot as plt

        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11, 4.5))
        fig.patch.set_facecolor("#0a0e1a")
        for ax in (ax1, ax2):
            ax.set_facecolor("#101729")
            ax.tick_params(colors="#eef5ff")
            ax.xaxis.label.set_color("#eef5ff")
            ax.yaxis.label.set_color("#eef5ff")
            ax.title.set_color("#00f0ff")

        trials = np.arange(1, 21)
        ax1.plot(trials, bfs_nodes, marker="o", color="#00f0ff", label="BFS (Uninformed)")
        ax1.plot(trials, astar_nodes, marker="s", color="#eb37c3", label="A* (Manhattan)")
        ax1.set_title("Nodes Expanded per Maze")
        ax1.set_xlabel("Maze Trial #")
        ax1.set_ylabel("Explored Cells")
        ax1.legend()
        ax1.grid(True, alpha=0.2)

        ax2.bar(["BFS", "A*"], [avg_bfs, avg_astar], color=["#00f0ff", "#eb37c3"], width=0.5)
        ax2.set_title("Mean Search Effort Comparison")
        ax2.set_ylabel("Mean Nodes Expanded")
        ax2.grid(True, axis="y", alpha=0.2)

        plt.tight_layout()
        output_img = "ai_benchmark_comparison.png"
        plt.savefig(output_img, dpi=150)
        print(f"Saved benchmark chart to: {output_img}")
        plt.show()
    except Exception as exc:
        print(f"Plot display skipped ({exc}), numerical benchmark completed.")


def run_game() -> None:
    """Initialize Pygame and run the main interactive game loop."""
    try:
        import pygame
    except ImportError:
        print(
            "[ERROR] Pygame is not installed. Run: pip install -r requirements.txt",
            file=sys.stderr,
        )
        sys.exit(1)

    from game.game_manager import GameManager
    from game.settings import FPS, GAME_TITLE, SCREEN_HEIGHT, SCREEN_WIDTH

    pygame.init()
    pygame.display.set_caption(GAME_TITLE)
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    clock = pygame.time.Clock()

    manager = GameManager(headless=False)
    running = True

    while running:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)  # Clamp dt for stability

        for event in pygame.event.get():
            if not manager.handle_event(event):
                running = False
                break

        if not running:
            break

        # Read continuous keyboard movement input (WASD or Arrow keys)
        keys = pygame.key.get_pressed()
        move_dx = 0.0
        move_dy = 0.0
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            move_dx -= 1.0
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            move_dx += 1.0
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            move_dy -= 1.0
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            move_dy += 1.0

        manager.update(dt, move_dx=move_dx, move_dy=move_dy)
        manager.render(screen)
        pygame.display.flip()

    pygame.quit()


def main() -> None:
    parser = argparse.ArgumentParser(description="AI Maze Wars – The Intelligent Arena")
    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="Run BFS vs A* algorithmic benchmark and generate Matplotlib comparison chart",
    )
    args = parser.parse_args()

    if args.benchmark:
        run_benchmark()
    else:
        run_game()


if __name__ == "__main__":
    main()
