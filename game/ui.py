"""
Sci-Fi User Interface Renderer & Interactive Neon Button Controls.

Renders:
- Main Menu Screen
- Active Gameplay Screen (Maze, Entities, AI Path Overlay, Live Telemetry HUD)
- Instructions Screen
- AI Algorithms Information Screen
- Round Results Screen
"""

import math
from typing import Dict, List, Optional, Tuple

import pygame

from game.ai_agent import AIAgent
from game.assets import AssetFactory
from game.effects import EffectManager
from game.maze import Maze
from game.player import Player
from game.settings import (
    COLOR_AI,
    COLOR_AI_EXPLORED,
    COLOR_AI_GLOW,
    COLOR_AI_PATH,
    COLOR_AI_TARGET,
    COLOR_BG_DARK,
    COLOR_BG_PANEL,
    COLOR_BG_PANEL_ALT,
    COLOR_BORDER_SUBTLE,
    COLOR_CYAN,
    COLOR_ELECTRIC_BLUE,
    COLOR_FLOOR,
    COLOR_FLOOR_GRID,
    COLOR_GOLD,
    COLOR_GREEN,
    COLOR_MAGENTA,
    COLOR_ORANGE,
    COLOR_PLAYER,
    COLOR_PLAYER_GLOW,
    COLOR_PURPLE,
    COLOR_RED,
    COLOR_TEXT_DIM,
    COLOR_WALL_BASE,
    COLOR_WALL_BORDER,
    COLOR_WALL_TOP,
    COLOR_WHITE,
    DifficultyConfig,
    HUD_WIDTH,
    MAZE_AREA_HEIGHT,
    MAZE_AREA_WIDTH,
    MAZE_AREA_X,
    MAZE_AREA_Y,
    SCREEN_HEIGHT,
    SCREEN_WIDTH,
)


class SciFiButton:
    """Interactive neon-styled button with hover glow and click hit-testing."""

    def __init__(
        self,
        rect: pygame.Rect,
        text: str,
        accent_color: Tuple[int, int, int] = COLOR_CYAN,
        subtext: str = "",
    ):
        self.rect = rect
        self.text = text
        self.subtext = subtext
        self.accent_color = accent_color
        self.hovered = False

    def update(self, mouse_pos: Tuple[int, int]) -> None:
        self.hovered = self.rect.collidepoint(mouse_pos)

    def is_clicked(self, event: pygame.event.Event) -> bool:
        return (
            event.type == pygame.MOUSEBUTTONDOWN
            and event.button == 1
            and self.rect.collidepoint(event.pos)
        )

    def draw(self, surface: pygame.Surface, assets: AssetFactory) -> None:
        bg_color = (26, 40, 70) if self.hovered else COLOR_BG_PANEL_ALT
        border_color = self.accent_color if self.hovered else COLOR_BORDER_SUBTLE

        # Subtle outer glow on hover
        if self.hovered:
            glow_rect = self.rect.inflate(8, 8)
            glow_surf = pygame.Surface(glow_rect.size, pygame.SRCALPHA)
            pygame.draw.rect(
                glow_surf, (*self.accent_color, 45), glow_surf.get_rect(), border_radius=10
            )
            surface.blit(glow_surf, glow_rect.topleft)

        pygame.draw.rect(surface, bg_color, self.rect, border_radius=8)
        pygame.draw.rect(surface, border_color, self.rect, width=2, border_radius=8)

        # Left accent bar
        bar_rect = pygame.Rect(self.rect.x + 6, self.rect.y + 8, 4, self.rect.height - 16)
        pygame.draw.rect(surface, self.accent_color, bar_rect, border_radius=2)

        title_font = assets.get_font(20, bold=True)
        title_surf = title_font.render(self.text, True, COLOR_WHITE)
        if self.subtext:
            title_rect = title_surf.get_rect(midleft=(self.rect.x + 22, self.rect.centery - 9))
            sub_font = assets.get_font(13)
            sub_surf = sub_font.render(self.subtext, True, COLOR_TEXT_DIM)
            sub_rect = sub_surf.get_rect(midleft=(self.rect.x + 22, self.rect.centery + 11))
            surface.blit(title_surf, title_rect)
            surface.blit(sub_surf, sub_rect)
        else:
            title_rect = title_surf.get_rect(center=self.rect.center)
            surface.blit(title_surf, title_rect)


class UIRenderer:
    """Handles rendering for all screens and HUD elements."""

    def __init__(self, assets: AssetFactory, effects: EffectManager):
        self.assets = assets
        self.effects = effects

        # Precompute glow sprites
        self.player_glow = assets.create_glow_circle(26, COLOR_PLAYER_GLOW, 110)
        self.ai_glow = assets.create_glow_circle(26, COLOR_AI_GLOW, 110)
        self.core_glow = assets.create_glow_circle(22, COLOR_GOLD, 95)
        self.exit_glow = assets.create_glow_circle(28, COLOR_GREEN, 100)

        # Menu Buttons
        cx = SCREEN_WIDTH // 2
        self.menu_buttons: Dict[str, SciFiButton] = {
            "play": SciFiButton(
                pygame.Rect(cx - 190, 315, 380, 58),
                "INITIALIZE ARENA (PLAY)",
                COLOR_CYAN,
                "Start Stage 1 or current campaign stage",
            ),
            "stage_select": SciFiButton(
                pygame.Rect(cx - 190, 388, 380, 54),
                "SELECT DIFFICULTY STAGE",
                COLOR_ELECTRIC_BLUE,
                "Cycle Easy (BFS) / Medium (A*) / Hard (Hybrid)",
            ),
            "instructions": SciFiButton(
                pygame.Rect(cx - 190, 457, 380, 54),
                "MISSION BRIEFING & CONTROLS",
                COLOR_PURPLE,
                "Rules, controls, hazards & progression",
            ),
            "ai_info": SciFiButton(
                pygame.Rect(cx - 190, 526, 380, 54),
                "AI ARCHITECTURE & ALGORITHMS",
                COLOR_MAGENTA,
                "BFS, A*, Goal-Based & Reflex Agents explained",
            ),
            "exit": SciFiButton(
                pygame.Rect(cx - 190, 595, 380, 50),
                "EXIT SIMULATION",
                COLOR_RED,
            ),
        }

        # Subscreen Back Button
        self.back_button = SciFiButton(
            pygame.Rect(44, SCREEN_HEIGHT - 74, 210, 48),
            "<- MAIN MENU",
            COLOR_CYAN,
        )

        # In-game HUD buttons
        hud_x = SCREEN_WIDTH - HUD_WIDTH - 12
        self.toggle_ai_vis_btn = SciFiButton(
            pygame.Rect(hud_x + 16, SCREEN_HEIGHT - 148, HUD_WIDTH - 32, 42),
            "AI VISION: ON [V]",
            COLOR_MAGENTA,
        )
        self.hud_restart_btn = SciFiButton(
            pygame.Rect(hud_x + 16, SCREEN_HEIGHT - 96, (HUD_WIDTH - 40) // 2, 40),
            "NEW MAZE [R]",
            COLOR_CYAN,
        )
        self.hud_menu_btn = SciFiButton(
            pygame.Rect(
                hud_x + 24 + (HUD_WIDTH - 40) // 2,
                SCREEN_HEIGHT - 96,
                (HUD_WIDTH - 40) // 2,
                40,
            ),
            "MENU [ESC]",
            COLOR_TEXT_DIM,
        )

        # Results Screen Buttons
        self.results_buttons: Dict[str, SciFiButton] = {
            "next_or_retry": SciFiButton(
                pygame.Rect(cx - 210, 545, 420, 56),
                "ADVANCE TO NEXT STAGE",
                COLOR_GREEN,
            ),
            "restart": SciFiButton(
                pygame.Rect(cx - 210, 613, 202, 48),
                "REPLAY STAGE",
                COLOR_CYAN,
            ),
            "menu": SciFiButton(
                pygame.Rect(cx + 8, 613, 202, 48),
                "MAIN MENU",
                COLOR_MAGENTA,
            ),
        }

    def draw_panel(
        self,
        surface: pygame.Surface,
        rect: pygame.Rect,
        border_color: Tuple[int, int, int] = COLOR_BORDER_SUBTLE,
        fill_color: Tuple[int, int, int] = COLOR_BG_PANEL,
    ) -> None:
        """Draw a sleek sci-fi bordered panel with corner accents."""
        pygame.draw.rect(surface, fill_color, rect, border_radius=10)
        pygame.draw.rect(surface, border_color, rect, width=2, border_radius=10)

        # Corner tech brackets
        corner_len = 12
        x, y, w, h = rect.x, rect.y, rect.width, rect.height
        pygame.draw.line(surface, COLOR_CYAN, (x, y + corner_len), (x, y), 2)
        pygame.draw.line(surface, COLOR_CYAN, (x, y), (x + corner_len, y), 2)
        pygame.draw.line(surface, COLOR_CYAN, (x + w - corner_len, y + h), (x + w, y + h), 2)
        pygame.draw.line(surface, COLOR_CYAN, (x + w, y + h - corner_len), (x + w, y + h), 2)

    def draw_main_menu(
        self,
        surface: pygame.Surface,
        selected_difficulty: DifficultyConfig,
        mouse_pos: Tuple[int, int],
    ) -> None:
        """Render the futuristic Main Menu screen."""
        surface.fill(COLOR_BG_DARK)
        self.effects.draw_background_grid(surface)

        cx = SCREEN_WIDTH // 2

        # Top badge
        badge_font = self.assets.get_font(14, bold=True, monospace=True)
        badge = badge_font.render(
            "AUTONOMOUS PATHFINDING & INTELLIGENT AGENTS SIMULATION", True, COLOR_CYAN
        )
        surface.blit(badge, badge.get_rect(center=(cx, 78)))

        # Main Title with subtle neon shadow
        title_font = self.assets.get_font(52, bold=True)
        shadow = title_font.render("AI MAZE WARS", True, (0, 95, 145))
        title = title_font.render("AI MAZE WARS", True, COLOR_WHITE)
        surface.blit(shadow, shadow.get_rect(center=(cx + 3, 133)))
        surface.blit(title, title.get_rect(center=(cx, 130)))

        sub_font = self.assets.get_font(24, bold=True)
        subtitle = sub_font.render("THE INTELLIGENT ARENA", True, COLOR_MAGENTA)
        surface.blit(subtitle, subtitle.get_rect(center=(cx, 180)))

        # Selected stage status pill
        pill_rect = pygame.Rect(cx - 250, 218, 500, 68)
        self.draw_panel(surface, pill_rect, COLOR_ELECTRIC_BLUE, COLOR_BG_PANEL)
        st_font = self.assets.get_font(16, bold=True)
        al_font = self.assets.get_font(14, monospace=True)
        st_surf = st_font.render(f"ACTIVE CONFIGURATION: {selected_difficulty.name}", True, COLOR_GOLD)
        al_surf = al_font.render(f"AI ENGINE: {selected_difficulty.algorithm_label}", True, COLOR_CYAN)
        surface.blit(st_surf, st_surf.get_rect(center=(cx, 240)))
        surface.blit(al_surf, al_surf.get_rect(center=(cx, 265)))

        # Buttons
        for btn in self.menu_buttons.values():
            btn.update(mouse_pos)
            btn.draw(surface, self.assets)

        # Footer
        foot_font = self.assets.get_font(13, monospace=True)
        foot = foot_font.render(
            "Controls: WASD / Arrow Keys  |  Toggle AI Path Overlay: [V]  |  New Maze: [R]",
            True,
            COLOR_TEXT_DIM,
        )
        surface.blit(foot, foot.get_rect(center=(cx, SCREEN_HEIGHT - 28)))
        self.effects.draw_particles(surface)

    def draw_instructions(self, surface: pygame.Surface, mouse_pos: Tuple[int, int]) -> None:
        """Render the Mission Briefing & Instructions screen."""
        surface.fill(COLOR_BG_DARK)
        self.effects.draw_background_grid(surface)

        cx = SCREEN_WIDTH // 2
        header_font = self.assets.get_font(36, bold=True)
        header = header_font.render("MISSION BRIEFING & GAME RULES", True, COLOR_CYAN)
        surface.blit(header, header.get_rect(center=(cx, 54)))

        cards = [
            (
                "1. OBJECTIVE & VICTORY",
                COLOR_GREEN,
                [
                    "• Race against the autonomous AI agent inside a procedural sci-fi lab.",
                    "• Collect the required quota of glowing Energy Cores before heading to the Exit.",
                    "• The first competitor to reach the active Exit Portal with enough cores wins!",
                    "• If the round timer expires first, the competitor with the higher score wins.",
                ],
            ),
            (
                "2. CONTROLS & TELEMETRY",
                COLOR_CYAN,
                [
                    "• Move Agent: W / A / S / D  or  Arrow Keys (Up / Down / Left / Right).",
                    "• Toggle AI Path Visualization: Press [V] to inspect AI search trees live.",
                    "• Regenerate Maze: Press [R] at any time for a fresh solvable maze.",
                    "• Return to Menu: Press [ESC].",
                ],
            ),
            (
                "3. LAB HAZARDS & SCORING",
                COLOR_GOLD,
                [
                    "• Energy Core Collected: +150 PTS  |  Exit Reached: +300 PTS + Time Bonus.",
                    "• Pulsing Plasma Nodes: Floor emitters charge up and discharge periodically.",
                    "• Stepping on an active red plasma node deducts -40 PTS (with brief shield).",
                ],
            ),
            (
                "4. PROGRESSIVE AI DIFFICULTY",
                COLOR_MAGENTA,
                [
                    "• Stage 1 (Easy): AI uses Breadth-First Search (BFS) at moderate speed.",
                    "• Stage 2 (Medium): AI upgrades to A* Search (Manhattan heuristic) + smart goals.",
                    "• Stage 3 (Hard): AI activates Goal-Based + Reflex hybrid control & hazard evasion.",
                ],
            ),
        ]

        card_w = 575
        card_h = 250
        positions = [(44, 102), (660, 102), (44, 374), (660, 374)]

        title_f = self.assets.get_font(20, bold=True)
        body_f = self.assets.get_font(15)

        for (title, accent, lines), (px, py) in zip(cards, positions):
            rect = pygame.Rect(px, py, card_w, card_h)
            self.draw_panel(surface, rect, accent)
            t_surf = title_f.render(title, True, accent)
            surface.blit(t_surf, (px + 20, py + 18))
            for idx, line in enumerate(lines):
                l_surf = body_f.render(line, True, COLOR_WHITE)
                surface.blit(l_surf, (px + 20, py + 58 + idx * 42))

        self.back_button.update(mouse_pos)
        self.back_button.draw(surface, self.assets)

    def draw_ai_info(self, surface: pygame.Surface, mouse_pos: Tuple[int, int]) -> None:
        """Render the AI Algorithms & Architecture demonstration screen."""
        surface.fill(COLOR_BG_DARK)
        self.effects.draw_background_grid(surface)

        cx = SCREEN_WIDTH // 2
        header_font = self.assets.get_font(34, bold=True)
        header = header_font.render("AI ARCHITECTURE & IMPLEMENTED ALGORITHMS", True, COLOR_MAGENTA)
        surface.blit(header, header.get_rect(center=(cx, 50)))

        sub_f = self.assets.get_font(15, monospace=True)
        sub = sub_f.render(
            "Press [V] during gameplay to visualize explored nodes (purple) and planned path (magenta)",
            True,
            COLOR_CYAN,
        )
        surface.blit(sub, sub.get_rect(center=(cx, 84)))

        blocks = [
            (
                "A. BREADTH-FIRST SEARCH (BFS) — Stage 1: Easy",
                COLOR_CYAN,
                [
                    "• Uninformed graph search using a FIFO queue (collections.deque).",
                    "• Explores the maze radially layer-by-layer from the AI's current cell.",
                    "• Guarantees the shortest path in unweighted grids, but expands many extra cells.",
                ],
            ),
            (
                "B. A* HEURISTIC SEARCH — Stage 2: Medium & Stage 3: Hard",
                COLOR_ELECTRIC_BLUE,
                [
                    "• Informed best-first search minimizing f(n) = g(n) + h(n) via a min-heap.",
                    "• Uses Manhattan Distance h(n) = |r1 - r2| + |c1 - c2| as an admissible heuristic.",
                    "• Expands significantly fewer nodes than BFS while finding optimal paths.",
                ],
            ),
            (
                "C. GOAL-BASED INTELLIGENT AGENT — Dynamic Target Selection",
                COLOR_GOLD,
                [
                    "• Evaluates world state: own position, uncollected cores, player position, and exit.",
                    "• Computes utility scores to select optimal core order before unlocking the exit.",
                    "• Continuously replans when cores are collected or hazards activate.",
                ],
            ),
            (
                "D. REFLEX-BASED AGENT — Stage 3: Hard Immediate Control",
                COLOR_MAGENTA,
                [
                    "• Executes fast Condition-Action (If-Then) rules prior to deliberative search.",
                    "• Immediately evades active plasma hazards and snatches adjacent/visible cores.",
                    "• Includes stall detection to break out of corridor deadlocks instantaneously.",
                ],
            ),
        ]

        title_f = self.assets.get_font(19, bold=True)
        body_f = self.assets.get_font(15)

        for idx, (title, accent, lines) in enumerate(blocks):
            rect = pygame.Rect(56, 112 + idx * 136, SCREEN_WIDTH - 112, 122)
            self.draw_panel(surface, rect, accent)
            surface.blit(title_f.render(title, True, accent), (rect.x + 20, rect.y + 12))
            for l_idx, line in enumerate(lines):
                surface.blit(
                    body_f.render(line, True, COLOR_WHITE),
                    (rect.x + 24, rect.y + 44 + l_idx * 24),
                )

        self.back_button.update(mouse_pos)
        self.back_button.draw(surface, self.assets)

    def _compute_maze_geometry(self, maze: Maze) -> Tuple[int, int, int]:
        """Compute pixel cell_size and top-left (origin_x, origin_y) so maze fits centered."""
        cell_w = MAZE_AREA_WIDTH // maze.cols
        cell_h = MAZE_AREA_HEIGHT // maze.rows
        cell_size = max(14, min(cell_w, cell_h))

        total_w = cell_size * maze.cols
        total_h = cell_size * maze.rows
        origin_x = MAZE_AREA_X + (MAZE_AREA_WIDTH - total_w) // 2
        origin_y = MAZE_AREA_Y + (MAZE_AREA_HEIGHT - total_h) // 2
        return cell_size, origin_x, origin_y

    def grid_to_pixel(self, maze: Maze, gx: float, gy: float) -> Tuple[int, int]:
        """Convert continuous cell coordinates (gx=col, gy=row) to screen pixels."""
        cell_size, ox, oy = self._compute_maze_geometry(maze)
        return int(ox + gx * cell_size), int(oy + gy * cell_size)

    def draw_gameplay(
        self,
        surface: pygame.Surface,
        maze: Maze,
        player: Player,
        ai_agent: AIAgent,
        difficulty: DifficultyConfig,
        time_remaining: float,
        show_ai_vis: bool,
        mouse_pos: Tuple[int, int],
        status_banner: str = "",
    ) -> None:
        """Render the complete active gameplay screen and live telemetry HUD."""
        surface.fill(COLOR_BG_DARK)
        self.effects.draw_background_grid(surface)

        cell_size, ox, oy = self._compute_maze_geometry(maze)
        arena_rect = pygame.Rect(
            ox - 8, oy - 8, cell_size * maze.cols + 16, cell_size * maze.rows + 16
        )
        self.draw_panel(surface, arena_rect, COLOR_CYAN, COLOR_BG_PANEL)

        # 1. Draw Floor & Walls
        for r in range(maze.rows):
            for c in range(maze.cols):
                rect = pygame.Rect(ox + c * cell_size, oy + r * cell_size, cell_size, cell_size)
                if maze.grid[r][c] == 1:
                    pygame.draw.rect(surface, COLOR_WALL_BASE, rect)
                    inner = rect.inflate(-4, -4)
                    if inner.width > 2 and inner.height > 2:
                        pygame.draw.rect(surface, COLOR_WALL_TOP, inner, border_radius=3)
                    # Subtle neon edge on walls adjacent to floor
                    if r + 1 < maze.rows and maze.grid[r + 1][c] == 0:
                        pygame.draw.line(
                            surface,
                            COLOR_WALL_BORDER,
                            (rect.left, rect.bottom - 1),
                            (rect.right - 1, rect.bottom - 1),
                            1,
                        )
                else:
                    pygame.draw.rect(surface, COLOR_FLOOR, rect)
                    pygame.draw.rect(surface, COLOR_FLOOR_GRID, rect, 1)

        # 2. AI Pathfinding Visualization Layer (Explored Nodes + Planned Route + Target)
        if show_ai_vis:
            vis_surf = pygame.Surface(
                (cell_size * maze.cols, cell_size * maze.rows), pygame.SRCALPHA
            )
            # Explored nodes
            for er, ec in ai_agent.explored_nodes:
                cell_rect = pygame.Rect(ec * cell_size + 2, er * cell_size + 2, cell_size - 4, cell_size - 4)
                pygame.draw.rect(vis_surf, COLOR_AI_EXPLORED, cell_rect, border_radius=3)

            # Planned path line & waypoints
            if len(ai_agent.planned_path) >= 2:
                pts = [
                    (int((c + 0.5) * cell_size), int((r + 0.5) * cell_size))
                    for r, c in ai_agent.planned_path
                ]
                pygame.draw.lines(vis_surf, COLOR_AI_PATH, False, pts, max(2, cell_size // 7))
                for pt in pts[1:]:
                    pygame.draw.circle(vis_surf, COLOR_AI_PATH, pt, max(2, cell_size // 9))

            # Highlight AI current target
            if ai_agent.current_target is not None:
                tr, tc = ai_agent.current_target
                t_rect = pygame.Rect(tc * cell_size + 2, tr * cell_size + 2, cell_size - 4, cell_size - 4)
                pygame.draw.rect(vis_surf, COLOR_AI_TARGET, t_rect, width=2, border_radius=4)

            surface.blit(vis_surf, (ox, oy))

        # 3. Pulsing Plasma/Laser Hazards
        warning_ratio = maze.get_hazard_warning_ratio()
        for hr, hc in maze.hazard_nodes:
            cx = ox + int((hc + 0.5) * cell_size)
            cy = oy + int((hr + 0.5) * cell_size)
            is_active = (hr, hc) in maze.active_hazards
            if is_active:
                rad = int(cell_size * 0.42)
                pygame.draw.circle(surface, COLOR_RED, (cx, cy), rad)
                pygame.draw.circle(surface, COLOR_WHITE, (cx, cy), max(2, rad // 3))
            else:
                rad = int(cell_size * (0.16 + 0.18 * warning_ratio))
                ring_color = COLOR_ORANGE if warning_ratio > 0.65 else (95, 65, 95)
                pygame.draw.circle(surface, ring_color, (cx, cy), rad, 2)

        # 4. Exit Portal
        er, ec = maze.exit_pos
        ex = ox + int((ec + 0.5) * cell_size)
        ey = oy + int((er + 0.5) * cell_size)
        pulse = 0.85 + 0.15 * math.sin(self.effects.pulse_time * 5.0)
        surface.blit(self.exit_glow, self.exit_glow.get_rect(center=(ex, ey)))
        exit_rad = int(cell_size * 0.38 * pulse)
        pygame.draw.circle(surface, COLOR_GREEN, (ex, ey), exit_rad, 3)
        pygame.draw.circle(surface, (180, 255, 220), (ex, ey), max(3, exit_rad // 2))

        # 5. Energy Cores
        for idx, (cr, cc) in enumerate(maze.energy_cores):
            cx = ox + int((cc + 0.5) * cell_size)
            cy = oy + int((cr + 0.5) * cell_size)
            bob = math.sin(self.effects.pulse_time * 4.5 + idx) * 2.0
            surface.blit(self.core_glow, self.core_glow.get_rect(center=(cx, int(cy + bob))))
            # Diamond crystal shape
            r_core = max(5, int(cell_size * 0.28))
            pts = [
                (cx, int(cy - r_core + bob)),
                (cx + r_core, int(cy + bob)),
                (cx, int(cy + r_core + bob)),
                (cx - r_core, int(cy + bob)),
            ]
            pygame.draw.polygon(surface, COLOR_GOLD, pts)
            pygame.draw.polygon(surface, COLOR_WHITE, pts, 1)

        # 6. Motion Trails & Entities (Player & AI)
        for trail, col in ((player.trail, COLOR_PLAYER), (ai_agent.trail, COLOR_AI)):
            if len(trail) >= 2:
                t_pts = [
                    (int(ox + tx * cell_size), int(oy + ty * cell_size)) for tx, ty in trail
                ]
                pygame.draw.lines(surface, col, False, t_pts, 2)

        # Human Player
        px = ox + int(player.x * cell_size)
        py = oy + int(player.y * cell_size)
        surface.blit(self.player_glow, self.player_glow.get_rect(center=(px, py)))
        p_rad = max(6, int(cell_size * 0.32))
        pygame.draw.circle(surface, COLOR_PLAYER, (px, py), p_rad)
        pygame.draw.circle(surface, COLOR_WHITE, (px, py), max(3, p_rad // 2))

        # AI Opponent
        ax = ox + int(ai_agent.x * cell_size)
        ay = oy + int(ai_agent.y * cell_size)
        surface.blit(self.ai_glow, self.ai_glow.get_rect(center=(ax, ay)))
        a_rad = max(6, int(cell_size * 0.32))
        pygame.draw.circle(surface, COLOR_AI, (ax, ay), a_rad)
        pygame.draw.rect(
            surface,
            COLOR_WHITE,
            pygame.Rect(ax - a_rad // 2, ay - a_rad // 2, a_rad, a_rad),
            2,
            border_radius=2,
        )

        # Burst particles
        self.effects.draw_particles(surface)

        # Top subtle status banner if active
        if status_banner:
            b_font = self.assets.get_font(15, bold=True)
            b_surf = b_font.render(status_banner, True, COLOR_GOLD)
            b_bg = b_surf.get_rect(center=(ox + (cell_size * maze.cols) // 2, oy + 16)).inflate(20, 8)
            pygame.draw.rect(surface, (12, 18, 34), b_bg, border_radius=6)
            pygame.draw.rect(surface, COLOR_GOLD, b_bg, 1, border_radius=6)
            surface.blit(b_surf, b_surf.get_rect(center=b_bg.center))

        # 7. Right-Side Telemetry HUD
        self._draw_hud(
            surface,
            player,
            ai_agent,
            difficulty,
            time_remaining,
            show_ai_vis,
            mouse_pos,
        )

    def _draw_hud(
        self,
        surface: pygame.Surface,
        player: Player,
        ai_agent: AIAgent,
        difficulty: DifficultyConfig,
        time_remaining: float,
        show_ai_vis: bool,
        mouse_pos: Tuple[int, int],
    ) -> None:
        """Render the live telemetry sidebar panel."""
        hud_x = SCREEN_WIDTH - HUD_WIDTH - 12
        hud_rect = pygame.Rect(hud_x, 20, HUD_WIDTH, SCREEN_HEIGHT - 40)
        self.draw_panel(surface, hud_rect, COLOR_ELECTRIC_BLUE, COLOR_BG_PANEL)

        f_title = self.assets.get_font(18, bold=True)
        f_sub = self.assets.get_font(13, monospace=True)
        f_stat = self.assets.get_font(15, bold=True)
        f_small = self.assets.get_font(13)

        y = 36
        surface.blit(f_title.render("ARENA TELEMETRY", True, COLOR_CYAN), (hud_x + 18, y))
        y += 28

        # Difficulty & Algorithm Card
        diff_card = pygame.Rect(hud_x + 14, y, HUD_WIDTH - 28, 76)
        pygame.draw.rect(surface, COLOR_BG_PANEL_ALT, diff_card, border_radius=8)
        pygame.draw.rect(surface, COLOR_PURPLE, diff_card, 1, border_radius=8)
        surface.blit(f_stat.render(difficulty.name, True, COLOR_GOLD), (hud_x + 24, y + 10))
        surface.blit(f_sub.render(ai_agent.active_mode_label, True, COLOR_CYAN), (hud_x + 24, y + 34))
        surface.blit(
            f_small.render(f"Core Quota: {difficulty.cores_required} / {difficulty.total_cores}", True, COLOR_WHITE),
            (hud_x + 24, y + 53),
        )
        y += 88

        # Timer Card
        timer_color = COLOR_RED if time_remaining <= 15.0 else COLOR_GREEN
        mins = int(max(0, time_remaining)) // 60
        secs = int(max(0, time_remaining)) % 60
        timer_card = pygame.Rect(hud_x + 14, y, HUD_WIDTH - 28, 46)
        pygame.draw.rect(surface, COLOR_BG_PANEL_ALT, timer_card, border_radius=8)
        pygame.draw.rect(surface, timer_color, timer_card, 1, border_radius=8)
        surface.blit(f_stat.render("COUNTDOWN TIMER", True, COLOR_TEXT_DIM), (hud_x + 24, y + 13))
        t_val = self.assets.get_font(20, bold=True, monospace=True).render(
            f"{mins:02d}:{secs:02d}", True, timer_color
        )
        surface.blit(t_val, (hud_x + HUD_WIDTH - 86, y + 11))
        y += 58

        # Human Player Card
        p_card = pygame.Rect(hud_x + 14, y, HUD_WIDTH - 28, 92)
        pygame.draw.rect(surface, COLOR_BG_PANEL_ALT, p_card, border_radius=8)
        pygame.draw.rect(surface, COLOR_PLAYER, p_card, 1, border_radius=8)
        surface.blit(f_stat.render("HUMAN AGENT (CYAN)", True, COLOR_PLAYER), (hud_x + 24, y + 10))
        surface.blit(f_small.render(f"Score: {player.score} PTS", True, COLOR_WHITE), (hud_x + 24, y + 36))
        p_status = (
            "EXIT UNLOCKED!"
            if player.cores_collected >= difficulty.cores_required
            else f"Cores: {player.cores_collected}/{difficulty.cores_required}"
        )
        surface.blit(
            f_small.render(
                p_status,
                True,
                COLOR_GREEN if player.cores_collected >= difficulty.cores_required else COLOR_GOLD,
            ),
            (hud_x + 24, y + 60),
        )
        y += 104

        # AI Opponent Card
        ai_card = pygame.Rect(hud_x + 14, y, HUD_WIDTH - 28, 178)
        pygame.draw.rect(surface, COLOR_BG_PANEL_ALT, ai_card, border_radius=8)
        pygame.draw.rect(surface, COLOR_AI, ai_card, 1, border_radius=8)
        surface.blit(f_stat.render("AI OPPONENT (MAGENTA)", True, COLOR_AI), (hud_x + 24, y + 10))
        surface.blit(f_small.render(f"Score: {ai_agent.score} PTS", True, COLOR_WHITE), (hud_x + 24, y + 35))
        ai_status = (
            "EXIT UNLOCKED!"
            if ai_agent.cores_collected >= difficulty.cores_required
            else f"Cores: {ai_agent.cores_collected}/{difficulty.cores_required}"
        )
        surface.blit(
            f_small.render(
                ai_status,
                True,
                COLOR_GREEN if ai_agent.cores_collected >= difficulty.cores_required else COLOR_GOLD,
            ),
            (hud_x + 24, y + 57),
        )
        surface.blit(
            f_sub.render(f"Nodes Expanded: {ai_agent.nodes_expanded_total}", True, COLOR_CYAN),
            (hud_x + 24, y + 83),
        )
        surface.blit(
            f_sub.render(f"Replans: {ai_agent.replan_count}", True, COLOR_CYAN),
            (hud_x + 24, y + 104),
        )
        # Wrap decision reason cleanly
        reason = ai_agent.last_decision_reason[:36]
        surface.blit(f_sub.render(reason, True, COLOR_ORANGE), (hud_x + 24, y + 128))
        surface.blit(
            f_small.render("Legend: [O] You  [#] AI  <> Core  (O) Exit", True, COLOR_TEXT_DIM),
            (hud_x + 20, y + 152),
        )

        # Interactive HUD Buttons
        self.toggle_ai_vis_btn.text = f"AI VISION: {'ON' if show_ai_vis else 'OFF'} [V]"
        self.toggle_ai_vis_btn.accent_color = COLOR_MAGENTA if show_ai_vis else COLOR_TEXT_DIM
        for btn in (self.toggle_ai_vis_btn, self.hud_restart_btn, self.hud_menu_btn):
            btn.update(mouse_pos)
            btn.draw(surface, self.assets)

    def draw_results(
        self,
        surface: pygame.Surface,
        winner_title: str,
        winner_subtitle: str,
        winner_color: Tuple[int, int, int],
        player: Player,
        ai_agent: AIAgent,
        difficulty: DifficultyConfig,
        time_taken: float,
        has_next_stage: bool,
        mouse_pos: Tuple[int, int],
    ) -> None:
        """Render the end-of-round Results & AI Performance Summary screen."""
        surface.fill(COLOR_BG_DARK)
        self.effects.draw_background_grid(surface)

        cx = SCREEN_WIDTH // 2
        panel = pygame.Rect(cx - 340, 62, 680, 456)
        self.draw_panel(surface, panel, winner_color, COLOR_BG_PANEL)

        w_font = self.assets.get_font(40, bold=True)
        s_font = self.assets.get_font(17)
        surface.blit(w_font.render(winner_title, True, winner_color), w_font.render(winner_title, True, winner_color).get_rect(center=(cx, 118)))
        surface.blit(s_font.render(winner_subtitle, True, COLOR_WHITE), s_font.render(winner_subtitle, True, COLOR_WHITE).get_rect(center=(cx, 160)))

        # Metadata rows
        m_font = self.assets.get_font(16, monospace=True)
        rows = [
            ("DIFFICULTY STAGE", difficulty.name, COLOR_GOLD),
            ("AI ALGORITHM USED", difficulty.algorithm_label, COLOR_CYAN),
            ("ROUND DURATION", f"{time_taken:.1f} seconds", COLOR_WHITE),
            ("HUMAN FINAL SCORE", f"{player.score} PTS  ({player.cores_collected} cores)", COLOR_PLAYER),
            ("AI FINAL SCORE", f"{ai_agent.score} PTS  ({ai_agent.cores_collected} cores)", COLOR_AI),
            ("AI SEARCH EFFICIENCY", f"{ai_agent.nodes_expanded_total} nodes expanded across {ai_agent.replan_count} plans", COLOR_MAGENTA),
        ]

        start_y = 205
        for idx, (label, val, col) in enumerate(rows):
            ry = start_y + idx * 46
            row_rect = pygame.Rect(cx - 300, ry, 600, 38)
            pygame.draw.rect(surface, COLOR_BG_PANEL_ALT, row_rect, border_radius=6)
            surface.blit(m_font.render(label, True, COLOR_TEXT_DIM), (row_rect.x + 16, ry + 10))
            v_surf = m_font.render(val, True, col)
            surface.blit(v_surf, v_surf.get_rect(midright=(row_rect.right - 16, row_rect.centery)))

        # Action Buttons
        next_btn = self.results_buttons["next_or_retry"]
        if has_next_stage:
            next_btn.text = "ADVANCE TO NEXT STAGE ->"
            next_btn.accent_color = COLOR_GREEN
        else:
            next_btn.text = "PLAY AGAIN (STAGE 1)"
            next_btn.accent_color = COLOR_GOLD

        for btn in self.results_buttons.values():
            btn.update(mouse_pos)
            btn.draw(surface, self.assets)

        self.effects.draw_particles(surface)
