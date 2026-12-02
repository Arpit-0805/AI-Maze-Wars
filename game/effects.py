"""
Procedural Sci-Fi Particle Effects, Ambient Background Grid, and Visual Polish.
"""

import math
import random
from dataclasses import dataclass
from typing import List, Tuple

import pygame

from game.settings import COLOR_CYAN, COLOR_ELECTRIC_BLUE, COLOR_MAGENTA, COLOR_PURPLE


@dataclass
class Particle:
    """Single glowing spark or floating ambient lab particle."""
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    size: float
    color: Tuple[int, int, int]


class EffectManager:
    """Manages burst particles (core pickups, hazard sparks) and ambient lab motes."""

    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.particles: List[Particle] = []
        self.ambient_nodes: List[Particle] = []
        self.pulse_time: float = 0.0
        self._init_ambient_nodes(32)

    def _init_ambient_nodes(self, count: int) -> None:
        palette = [COLOR_CYAN, COLOR_ELECTRIC_BLUE, COLOR_PURPLE, COLOR_MAGENTA]
        for _ in range(count):
            self.ambient_nodes.append(
                Particle(
                    x=random.uniform(0, self.width),
                    y=random.uniform(0, self.height),
                    vx=random.uniform(-14, 14),
                    vy=random.uniform(-14, 14),
                    life=1.0,
                    max_life=1.0,
                    size=random.uniform(1.5, 3.2),
                    color=random.choice(palette),
                )
            )

    def spawn_burst(
        self,
        x: float,
        y: float,
        color: Tuple[int, int, int],
        count: int = 22,
        speed_range: Tuple[float, float] = (45.0, 175.0),
    ) -> None:
        """Emit a radial burst of glowing energy particles at pixel coordinates (x, y)."""
        for _ in range(count):
            angle = random.uniform(0, math.tau)
            speed = random.uniform(*speed_range)
            life = random.uniform(0.35, 0.75)
            self.particles.append(
                Particle(
                    x=x,
                    y=y,
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed,
                    life=life,
                    max_life=life,
                    size=random.uniform(2.0, 4.5),
                    color=color,
                )
            )

    def update(self, dt: float) -> None:
        """Advance particle positions and lifetimes."""
        self.pulse_time += dt

        for node in self.ambient_nodes:
            node.x = (node.x + node.vx * dt) % self.width
            node.y = (node.y + node.vy * dt) % self.height

        alive: List[Particle] = []
        for p in self.particles:
            p.life -= dt
            if p.life > 0:
                p.x += p.vx * dt
                p.y += p.vy * dt
                p.vx *= 0.94
                p.vy *= 0.94
                alive.append(p)
        self.particles = alive

    def draw_background_grid(self, surface: pygame.Surface) -> None:
        """Render subtle animated sci-fi laboratory background lines and floating nodes."""
        spacing = 48
        grid_surf = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for x in range(0, self.width, spacing):
            pygame.draw.line(grid_surf, (0, 210, 255, 14), (x, 0), (x, self.height), 1)
        for y in range(0, self.height, spacing):
            pygame.draw.line(grid_surf, (0, 210, 255, 14), (0, y), (self.width, y), 1)

        for node in self.ambient_nodes:
            alpha = int(45 + 30 * math.sin(self.pulse_time * 2.0 + node.x * 0.01))
            pygame.draw.circle(
                grid_surf,
                (*node.color, max(15, min(110, alpha))),
                (int(node.x), int(node.y)),
                int(node.size),
            )
        surface.blit(grid_surf, (0, 0))

    def draw_particles(self, surface: pygame.Surface) -> None:
        """Render active burst particles with additive-like alpha fade."""
        if not self.particles:
            return
        layer = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        for p in self.particles:
            ratio = max(0.0, p.life / p.max_life)
            alpha = int(235 * ratio)
            radius = max(1, int(p.size * ratio))
            pygame.draw.circle(layer, (*p.color, alpha), (int(p.x), int(p.y)), radius)
        surface.blit(layer, (0, 0))
