"""
Procedural Sci-Fi Graphics & Font Factory.
Generates crisp fonts, glowing sprites, and laboratory tiles without external image files.
"""

from typing import Dict, Tuple
import pygame


class AssetFactory:
    """Provides cached fonts and procedural surfaces for crisp rendering."""

    def __init__(self):
        self._fonts: Dict[Tuple[str, int, bool], pygame.font.Font] = {}

    def get_font(self, size: int, bold: bool = False, monospace: bool = False) -> pygame.font.Font:
        """Retrieve or create a cached system font with clean fallback."""
        key = ("mono" if monospace else "sans", size, bold)
        if key not in self._fonts:
            preferred = (
                ["consolas", "dejavusansmono", "couriernew", "monospace"]
                if monospace
                else ["segoeui", "bahnschrift", "dejavusans", "arial", "sans"]
            )
            font_path = pygame.font.match_font(",".join(preferred), bold=bold)
            self._fonts[key] = pygame.font.Font(font_path, size)
        return self._fonts[key]

    @staticmethod
    def create_glow_circle(radius: int, color: Tuple[int, int, int], max_alpha: int = 120) -> pygame.Surface:
        """Generate a smooth radial glow surface."""
        size = radius * 2
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        steps = max(4, radius // 2)
        for i in range(steps, 0, -1):
            frac = i / steps
            r = int(radius * frac)
            alpha = int(max_alpha * ((1.0 - frac) ** 1.6))
            pygame.draw.circle(surf, (*color, alpha), (radius, radius), r)
        return surf
