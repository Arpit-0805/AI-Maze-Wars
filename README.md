# AI MAZE WARS – THE INTELLIGENT ARENA

A 2D top-down sci-fi strategy and pathfinding game built in Python and Pygame for a college **Artificial Intelligence and Its Applications** hackathon / CA2 demonstration. A human player competes in real time against an autonomous AI opponent inside a procedurally generated laboratory maze.

## Key Features
- **Procedural Solvable Mazes:** Generated via Recursive Backtracking with controlled tactical loops and validated with BFS so every energy core and the exit portal are reachable.
- **Genuine AI Algorithms (No Random Movement):**
  - **Stage 1 (Easy):** Breadth-First Search (`BFS`) for shortest unweighted paths.
  - **Stage 2 (Medium):** `A*` Search using Manhattan distance $h(n) = |r_1 - r_2| + |c_1 - c_2|$ and utility-based core targeting.
  - **Stage 3 (Hard):** Hybrid **Goal-Based + Reflex-Based Agent** combining `A*` dynamic replanning, hazard cost penalties, and condition-action reflexes.
- **Live AI Vision Overlay (`[V]`):** Displays explored search cells (purple), planned trajectory (magenta), and active target lock (gold) in real time.
- **Sci-Fi Laboratory Theme:** Custom procedural neon graphics, animated particle bursts, pulsing plasma hazards, and live telemetry HUD with zero external image dependencies.
- **Algorithmic Benchmark Mode (`--benchmark`):** Runs a 20-maze empirical comparison of BFS vs. A* using NumPy and generates a Matplotlib chart.

## Technologies Used
- **Python 3.10+** (compatible with Python 3.11+)
- **Pygame** (`>=2.5.0`) — 2D rendering, input handling, and game loop
- **NumPy** (`>=1.24.0`) — Statistical aggregation for pathfinding benchmarks
- **Matplotlib** (`>=3.7.0`) — Performance comparison plots (`BFS` vs. `A*`)

## Installation & How to Run

### Windows (One-Click)
Double-click `run.bat` or execute in Command Prompt:
```bat
run.bat
```

### Windows (Manual PowerShell)
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

### Linux / macOS
```bash
chmod +x run.sh
./run.sh
```

### Run AI Benchmark Plotter (Optional)
```bash
python main.py --benchmark
```

## Controls & Game Rules
| Key | Action |
| :--- | :--- |
| **W A S D** or **Arrow Keys** | Move Human Agent through the laboratory |
| **V** | Toggle AI Pathfinding Visualization (explored nodes & planned path) |
| **R** | Generate a fresh random maze and restart the current stage |
| **ESC** | Return to the Main Menu |

**Rules:**
1. Both competitors start in separate corners of the laboratory.
2. Collect the stage's required quota of glowing **Energy Cores** (`+150 PTS` each) to unlock the green **Exit Portal**.
3. Avoid pulsing red **Plasma Nodes** (`-40 PTS` penalty when active).
4. The first competitor to reach the Exit Portal after meeting the core quota wins (`+300 PTS` + time bonus).

## Running Unit Tests
```bash
python -m unittest discover -s tests -v
```

## Project Structure
```text
AI_MAZE_WARS/
├── main.py                  # Entry point (interactive Pygame game + --benchmark CLI)
├── requirements.txt         # Python dependencies
├── README.md                # Project documentation
├── run.bat                  # Windows launcher
├── run.sh                   # Linux/macOS launcher
├── game/                    # Core game mechanics, maze generator, entities, UI & effects
├── algorithms/              # BFS, A*, and Reflex Agent modules
├── tests/                   # Automated unit & integration test suite
└── docs/                    # Detailed AI algorithm explanations for viva/presentation
```

## Suggested 4-Member Team Contribution Split
1. **AI & Search Lead:** `algorithms/bfs.py`, `algorithms/astar.py`, `algorithms/reflex_agent.py`, and benchmark visualization.
2. **Environment & Procedural Generation Lead:** `game/maze.py` (Recursive Backtracking, loop carving, reachability validation, plasma hazards).
3. **Gameplay & Agent Integration Lead:** `game/player.py`, `game/ai_agent.py`, `game/game_manager.py` (collisions, progressive stages, scoring).
4. **UI/UX, Visual Effects & QA Lead:** `game/ui.py`, `game/effects.py`, `game/assets.py`, `tests/`, and `docs/AI_ALGORITHMS.md`.

## Future Improvements
- Add Minimax / Alpha-Beta adversarial prediction when player and AI compete for the final core.
- Add Jump Point Search (JPS) or Bidirectional A* as a Stage 4 expert mode.
- Export match telemetry logs to CSV for post-game Matplotlib analytics.
