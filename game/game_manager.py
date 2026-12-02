"""
Central Game State Machine, Round Progression, Collision Resolution,
and Optional Matplotlib AI Benchmark Visualization.
"""

from typing import Dict, List, Optional, Tuple
import pygame

from game.ai_agent import AIAgent
from game.assets import AssetFactory
from game.effects import EffectManager
from game.maze import Maze
from game.player import Player
from game.settings import (
    COLOR_AI,
    COLOR_CYAN,
    COLOR_GOLD,
    COLOR_GREEN,
    COLOR_PLAYER,
    COLOR_RED,
    DIFFICULTIES,
    DIFFICULTY_ORDER,
    DifficultyConfig,
    SCORE_CORE_COLLECTED,
    SCORE_EXIT_REACHED,
    SCORE_HAZARD_PENALTY,
    SCORE_TIME_BONUS_PER_SEC,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
    STATE_AI_INFO,
    STATE_INSTRUCTIONS,
    STATE_MENU,
    STATE_PLAYING,
    STATE_RESULTS,
)
from game.ui import UIRenderer


class GameManager:
    """
    Coordinates screens, game loop updates, progressive difficulty transitions,
    scoring, and AI pathfinding metrics.
    """

    def __init__(self, headless: bool = False):
        self.headless = headless
        self.state: str = STATE_MENU
        self.current_stage: int = 1
        self.difficulty: DifficultyConfig = DIFFICULTIES[self.current_stage]

        self.maze: Maze = Maze(
            rows=self.difficulty.maze_rows,
            cols=self.difficulty.maze_cols,
            total_cores=self.difficulty.total_cores,
            hazard_count=self.difficulty.hazard_count,
        )
        self.player: Player = Player(self.maze.player_start, self.difficulty.player_speed)
        self.ai_agent: AIAgent = AIAgent(self.maze.ai_start, self.difficulty)

        self.time_remaining: float = float(self.difficulty.round_time_seconds)
        self.time_taken: float = 0.0
        self.show_ai_visualization: bool = True
        self.status_banner: str = ""
        self.banner_timer: float = 0.0

        # Results state
        self.winner_title: str = ""
        self.winner_subtitle: str = ""
        self.winner_color: Tuple[int, int, int] = COLOR_CYAN
        self.player_won_round: bool = False

        # Match history for optional Matplotlib analytics
        self.match_history: List[Dict[str, object]] = []

        if not self.headless:
            self.assets = AssetFactory()
            self.effects = EffectManager(SCREEN_WIDTH, SCREEN_HEIGHT)
            self.ui = UIRenderer(self.assets, self.effects)
        else:
            self.assets = None
            self.effects = None
            self.ui = None

    def set_stage(self, stage_num: int) -> None:
        """Select difficulty stage (1=Easy, 2=Medium, 3=Hard)."""
        if stage_num not in DIFFICULTIES:
            stage_num = 1
        self.current_stage = stage_num
        self.difficulty = DIFFICULTIES[stage_num]

    def cycle_stage(self) -> None:
        """Cycle between Stage 1 -> Stage 2 -> Stage 3 on the main menu."""
        idx = DIFFICULTY_ORDER.index(self.current_stage)
        next_stage = DIFFICULTY_ORDER[(idx + 1) % len(DIFFICULTY_ORDER)]
        self.set_stage(next_stage)

    def start_new_round(self, seed: Optional[int] = None) -> None:
        """Generate a fresh solvable maze and reset player & AI for the current stage."""
        self.difficulty = DIFFICULTIES[self.current_stage]
        self.maze = Maze(
            rows=self.difficulty.maze_rows,
            cols=self.difficulty.maze_cols,
            total_cores=self.difficulty.total_cores,
            hazard_count=self.difficulty.hazard_count,
            seed=seed,
        )
        self.player.reset(self.maze.player_start, self.difficulty.player_speed)
        self.ai_agent.reset(self.maze.ai_start, self.difficulty)

        self.time_remaining = float(self.difficulty.round_time_seconds)
        self.time_taken = 0.0
        self.player_won_round = False
        self.state = STATE_PLAYING
        self._show_banner(
            f"{self.difficulty.name} — Collect {self.difficulty.cores_required} Energy Cores!",
            3.0,
        )

    def _show_banner(self, text: str, duration: float = 2.2) -> None:
        self.status_banner = text
        self.banner_timer = duration

    def handle_event(self, event: pygame.event.Event) -> bool:
        """
        Process a single Pygame event. Returns False if the user requested to quit.
        """
        if event.type == pygame.QUIT:
            return False

        if self.state == STATE_MENU and self.ui is not None:
            if self.ui.menu_buttons["play"].is_clicked(event):
                self.start_new_round()
            elif self.ui.menu_buttons["stage_select"].is_clicked(event):
                self.cycle_stage()
            elif self.ui.menu_buttons["instructions"].is_clicked(event):
                self.state = STATE_INSTRUCTIONS
            elif self.ui.menu_buttons["ai_info"].is_clicked(event):
                self.state = STATE_AI_INFO
            elif self.ui.menu_buttons["exit"].is_clicked(event):
                return False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    self.start_new_round()
                elif event.key == pygame.K_TAB:
                    self.cycle_stage()

        elif self.state in (STATE_INSTRUCTIONS, STATE_AI_INFO) and self.ui is not None:
            if self.ui.back_button.is_clicked(event) or (
                event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_BACKSPACE)
            ):
                self.state = STATE_MENU

        elif self.state == STATE_PLAYING:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_v:
                    self.show_ai_visualization = not self.show_ai_visualization
                elif event.key == pygame.K_r:
                    self.start_new_round()
                elif event.key == pygame.K_ESCAPE:
                    self.state = STATE_MENU

            if self.ui is not None:
                if self.ui.toggle_ai_vis_btn.is_clicked(event):
                    self.show_ai_visualization = not self.show_ai_visualization
                elif self.ui.hud_restart_btn.is_clicked(event):
                    self.start_new_round()
                elif self.ui.hud_menu_btn.is_clicked(event):
                    self.state = STATE_MENU

        elif self.state == STATE_RESULTS and self.ui is not None:
            if self.ui.results_buttons["next_or_retry"].is_clicked(event):
                if self.player_won_round and self.current_stage < max(DIFFICULTY_ORDER):
                    self.set_stage(self.current_stage + 1)
                elif not self.player_won_round:
                    # Retry current stage or advance if user desires
                    pass
                else:
                    self.set_stage(1)
                self.start_new_round()
            elif self.ui.results_buttons["restart"].is_clicked(event):
                self.start_new_round()
            elif self.ui.results_buttons["menu"].is_clicked(event):
                self.state = STATE_MENU
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_SPACE):
                    if self.player_won_round and self.current_stage < max(DIFFICULTY_ORDER):
                        self.set_stage(self.current_stage + 1)
                    self.start_new_round()
                elif event.key == pygame.K_ESCAPE:
                    self.state = STATE_MENU

        return True

    def update(self, dt: float, move_dx: float = 0.0, move_dy: float = 0.0) -> None:
        """Advance simulation state by `dt` seconds."""
        if self.effects is not None:
            self.effects.update(dt)

        if self.state != STATE_PLAYING:
            return

        if self.banner_timer > 0.0:
            self.banner_timer = max(0.0, self.banner_timer - dt)
            if self.banner_timer == 0.0:
                self.status_banner = ""

        # Update countdown timer
        self.time_remaining -= dt
        self.time_taken += dt

        # Update dynamic laboratory plasma hazards
        self.maze.update_hazards(dt)

        # Move Human Player
        self.player.move(self.maze.grid, move_dx, move_dy, dt)

        # Update AI Opponent
        self.ai_agent.update(
            grid=self.maze.grid,
            remaining_cores=self.maze.energy_cores,
            exit_pos=self.maze.exit_pos,
            active_hazards=self.maze.active_hazards,
            hazard_penalties=self.maze.get_hazard_penalties(),
            player_pos=self.player.grid_pos,
            dt=dt,
        )

        # Check Energy Core Pickups
        self._resolve_core_pickups()

        # Check Plasma Hazard Collisions
        self._resolve_hazards()

        # Check Victory / Timeout Conditions
        self._check_round_end()

    def _resolve_core_pickups(self) -> None:
        """Check if either Player or AI collected an energy core on their grid cell."""
        p_cell = self.player.grid_pos
        if p_cell in self.maze.energy_cores:
            self.maze.energy_cores.remove(p_cell)
            self.player.cores_collected += 1
            self.player.score += SCORE_CORE_COLLECTED
            if self.ui is not None and self.effects is not None:
                px, py = self.ui.grid_to_pixel(self.maze, p_cell[1] + 0.5, p_cell[0] + 0.5)
                self.effects.spawn_burst(px, py, COLOR_GOLD, count=24)
            if self.player.cores_collected == self.difficulty.cores_required:
                self._show_banner("HUMAN QUOTA COMPLETE! REACH THE GREEN EXIT PORTAL!", 2.8)

        ai_cell = self.ai_agent.grid_pos
        if ai_cell in self.maze.energy_cores:
            self.maze.energy_cores.remove(ai_cell)
            self.ai_agent.cores_collected += 1
            self.ai_agent.score += SCORE_CORE_COLLECTED
            if self.ui is not None and self.effects is not None:
                ax, ay = self.ui.grid_to_pixel(self.maze, ai_cell[1] + 0.5, ai_cell[0] + 0.5)
                self.effects.spawn_burst(ax, ay, COLOR_AI, count=20)
            if self.ai_agent.cores_collected == self.difficulty.cores_required:
                self._show_banner("WARNING: AI QUOTA COMPLETE! AI HEADING TO EXIT!", 2.8)

    def _resolve_hazards(self) -> None:
        """Apply score penalties if Player or AI steps into an active plasma node."""
        if self.player.check_hazard_collision(self.maze.active_hazards):
            self.player.score = max(0, self.player.score - SCORE_HAZARD_PENALTY)
            self._show_banner(f"PLASMA SHOCK! -{SCORE_HAZARD_PENALTY} PTS", 1.5)
            if self.ui is not None and self.effects is not None:
                px, py = self.ui.grid_to_pixel(self.maze, self.player.x, self.player.y)
                self.effects.spawn_burst(px, py, COLOR_RED, count=18)

        if self.ai_agent.check_hazard_collision(self.maze.active_hazards):
            self.ai_agent.score = max(0, self.ai_agent.score - SCORE_HAZARD_PENALTY)
            if self.ui is not None and self.effects is not None:
                ax, ay = self.ui.grid_to_pixel(self.maze, self.ai_agent.x, self.ai_agent.y)
                self.effects.spawn_burst(ax, ay, COLOR_RED, count=18)

    def _check_round_end(self) -> None:
        """Evaluate win/loss/timeout conditions."""
        player_ready = self.player.cores_collected >= self.difficulty.cores_required
        ai_ready = self.ai_agent.cores_collected >= self.difficulty.cores_required

        # 1. Human reaches exit with quota
        if player_ready and self.player.grid_pos == self.maze.exit_pos:
            time_bonus = int(max(0, self.time_remaining)) * SCORE_TIME_BONUS_PER_SEC
            self.player.score += SCORE_EXIT_REACHED + time_bonus
            self._finalize_round(
                winner_title="VICTORY — HUMAN AGENT WINS!",
                winner_subtitle=f"Exit reached with {self.player.cores_collected} cores (+{time_bonus} time bonus)",
                winner_color=COLOR_GREEN,
                player_won=True,
            )
            return

        # 2. AI reaches exit with quota
        if ai_ready and self.ai_agent.grid_pos == self.maze.exit_pos:
            time_bonus = int(max(0, self.time_remaining)) * SCORE_TIME_BONUS_PER_SEC
            self.ai_agent.score += SCORE_EXIT_REACHED + time_bonus
            self._finalize_round(
                winner_title="DEFEAT — AI OPPONENT WINS!",
                winner_subtitle=f"{self.difficulty.algorithm_label} reached the exit first!",
                winner_color=COLOR_AI,
                player_won=False,
            )
            return

        # 3. Countdown timer expired
        if self.time_remaining <= 0.0:
            self.time_remaining = 0.0
            if self.player.score > self.ai_agent.score:
                self._finalize_round(
                    winner_title="TIME EXPIRED — HUMAN WINS ON POINTS!",
                    winner_subtitle=f"Final Score: {self.player.score} vs AI {self.ai_agent.score}",
                    winner_color=COLOR_PLAYER,
                    player_won=True,
                )
            elif self.ai_agent.score > self.player.score:
                self._finalize_round(
                    winner_title="TIME EXPIRED — AI WINS ON POINTS!",
                    winner_subtitle=f"Final Score: AI {self.ai_agent.score} vs Human {self.player.score}",
                    winner_color=COLOR_AI,
                    player_won=False,
                )
            else:
                self._finalize_round(
                    winner_title="TIME EXPIRED — TACTICAL DRAW!",
                    winner_subtitle=f"Both competitors tied at {self.player.score} PTS",
                    winner_color=COLOR_GOLD,
                    player_won=False,
                )

    def _finalize_round(
        self,
        winner_title: str,
        winner_subtitle: str,
        winner_color: Tuple[int, int, int],
        player_won: bool,
    ) -> None:
        self.winner_title = winner_title
        self.winner_subtitle = winner_subtitle
        self.winner_color = winner_color
        self.player_won_round = player_won
        self.state = STATE_RESULTS

        self.match_history.append(
            {
                "stage": self.difficulty.name,
                "algorithm": self.difficulty.algorithm_label,
                "player_score": self.player.score,
                "ai_score": self.ai_agent.score,
                "nodes_expanded": self.ai_agent.nodes_expanded_total,
                "time_taken": round(self.time_taken, 2),
                "player_won": player_won,
            }
        )

    def render(self, surface: pygame.Surface) -> None:
        """Render the current screen state to the target Pygame surface."""
        if self.ui is None:
            return
        mouse_pos = pygame.mouse.get_pos()

        if self.state == STATE_MENU:
            self.ui.draw_main_menu(surface, self.difficulty, mouse_pos)
        elif self.state == STATE_INSTRUCTIONS:
            self.ui.draw_instructions(surface, mouse_pos)
        elif self.state == STATE_AI_INFO:
            self.ui.draw_ai_info(surface, mouse_pos)
        elif self.state == STATE_PLAYING:
            self.ui.draw_gameplay(
                surface=surface,
                maze=self.maze,
                player=self.player,
                ai_agent=self.ai_agent,
                difficulty=self.difficulty,
                time_remaining=self.time_remaining,
                show_ai_vis=self.show_ai_visualization,
                mouse_pos=mouse_pos,
                status_banner=self.status_banner,
            )
        elif self.state == STATE_RESULTS:
            has_next = self.player_won_round and self.current_stage < max(DIFFICULTY_ORDER)
            self.ui.draw_results(
                surface=surface,
                winner_title=self.winner_title,
                winner_subtitle=self.winner_subtitle,
                winner_color=self.winner_color,
                player=self.player,
                ai_agent=self.ai_agent,
                difficulty=self.difficulty,
                time_taken=self.time_taken,
                has_next_stage=has_next,
                mouse_pos=mouse_pos,
            )
