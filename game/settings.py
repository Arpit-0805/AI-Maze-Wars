"""
Centralized configuration, color palette, difficulty parameters, and constants
for AI Maze Wars – The Intelligent Arena.
"""

from dataclasses import dataclass
from typing import Dict, Tuple

# Window & Frame Settings
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 760
FPS = 60
GAME_TITLE = "AI MAZE WARS – THE INTELLIGENT ARENA"

# Layout Regions
HUD_WIDTH = 340
MAZE_AREA_X = 28
MAZE_AREA_Y = 28
MAZE_AREA_WIDTH = SCREEN_WIDTH - HUD_WIDTH - 48
MAZE_AREA_HEIGHT = SCREEN_HEIGHT - 56

# Sci-Fi Laboratory Color Palette (RGB / RGBA)
COLOR_BG_DARK = (10, 14, 26)          # Deep laboratory navy
COLOR_BG_PANEL = (16, 23, 41)         # HUD panel slate
COLOR_BG_PANEL_ALT = (22, 32, 56)     # Elevated card background
COLOR_FLOOR = (18, 26, 44)            # Maze floor tile
COLOR_FLOOR_GRID = (28, 40, 66)       # Subtle circuit grid lines
COLOR_WALL_BASE = (30, 46, 78)        # Metallic wall body
COLOR_WALL_TOP = (46, 72, 118)        # Beveled wall highlight
COLOR_WALL_BORDER = (0, 210, 255)     # Cyan neon wall trim

COLOR_CYAN = (0, 240, 255)            # Primary neon cyan
COLOR_ELECTRIC_BLUE = (45, 135, 255)  # Electric blue accent
COLOR_MAGENTA = (235, 55, 195)        # AI opponent & highlight magenta
COLOR_PURPLE = (145, 70, 255)         # Secondary purple
COLOR_GOLD = (255, 205, 55)           # Energy core gold
COLOR_GREEN = (45, 235, 145)          # Exit portal / success green
COLOR_RED = (255, 70, 95)             # Laser hazard / alert red
COLOR_ORANGE = (255, 150, 50)         # Warning / reflex highlight
COLOR_WHITE = (238, 245, 255)
COLOR_TEXT_DIM = (145, 165, 198)
COLOR_BORDER_SUBTLE = (48, 68, 108)

# Player & AI Entity Colors
COLOR_PLAYER = (0, 235, 255)
COLOR_PLAYER_GLOW = (0, 150, 220)
COLOR_AI = (240, 60, 200)
COLOR_AI_GLOW = (170, 35, 165)

# AI Visualization Overlay Colors (RGBA)
COLOR_AI_EXPLORED = (145, 70, 255, 55)
COLOR_AI_PATH = (240, 60, 200, 145)
COLOR_AI_TARGET = (255, 205, 55, 200)

# Scoring Rules
SCORE_CORE_COLLECTED = 150
SCORE_EXIT_REACHED = 300
SCORE_TIME_BONUS_PER_SEC = 5
SCORE_HAZARD_PENALTY = 40

# Game States
STATE_MENU = "MENU"
STATE_PLAYING = "PLAYING"
STATE_INSTRUCTIONS = "INSTRUCTIONS"
STATE_AI_INFO = "AI_INFO"
STATE_RESULTS = "RESULTS"


@dataclass(frozen=True)
class DifficultyConfig:
    """Configuration parameters for each progressive difficulty stage."""
    stage_number: int
    name: str
    algorithm_label: str
    algorithm_key: str        # "BFS", "ASTAR", "ASTAR_HYBRID"
    maze_rows: int            # Must be odd numbers for recursive backtracker
    maze_cols: int            # Must be odd numbers for recursive backtracker
    total_cores: int
    cores_required: int
    round_time_seconds: int
    player_speed: float       # Cells per second
    ai_speed: float           # Cells per second
    ai_replan_interval: float # Seconds between deliberative replans
    hazard_count: int         # Pulsing laser/EMP floor nodes
    use_reflex: bool
    use_smart_target: bool
    description: str


DIFFICULTIES: Dict[int, DifficultyConfig] = {
    1: DifficultyConfig(
        stage_number=1,
        name="STAGE 1: EASY",
        algorithm_label="BFS (Breadth-First Search)",
        algorithm_key="BFS",
        maze_rows=15,
        maze_cols=19,
        total_cores=5,
        cores_required=3,
        round_time_seconds=90,
        player_speed=5.4,
        ai_speed=4.2,
        ai_replan_interval=0.35,
        hazard_count=2,
        use_reflex=False,
        use_smart_target=False,
        description="AI uses Breadth-First Search to find shortest unweighted paths.",
    ),
    2: DifficultyConfig(
        stage_number=2,
        name="STAGE 2: MEDIUM",
        algorithm_label="A* Search (Manhattan Heuristic)",
        algorithm_key="ASTAR",
        maze_rows=19,
        maze_cols=23,
        total_cores=7,
        cores_required=4,
        round_time_seconds=105,
        player_speed=5.6,
        ai_speed=5.0,
        ai_replan_interval=0.35,
        hazard_count=4,
        use_reflex=False,
        use_smart_target=True,
        description="AI uses A* with Manhattan heuristic and prioritizes nearby cores.",
    ),
    3: DifficultyConfig(
        stage_number=3,
        name="STAGE 3: HARD",
        algorithm_label="A* + Goal-Based + Reflex Agent",
        algorithm_key="ASTAR_HYBRID",
        maze_rows=21,
        maze_cols=27,
        total_cores=9,
        cores_required=5,
        round_time_seconds=120,
        player_speed=5.8,
        ai_speed=5.65,
        ai_replan_interval=0.40,
        hazard_count=6,
        use_reflex=True,
        use_smart_target=True,
        description="Hybrid Goal-Based & Reflex AI with dynamic A* replanning.",
    ),
}

DIFFICULTY_ORDER: Tuple[int, ...] = (1, 2, 3)
