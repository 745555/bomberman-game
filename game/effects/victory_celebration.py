"""
Victory celebration — realistic confetti, fireworks, and finale sequence
after completing all 3 stages.
"""

import pygame
import random
import math
from typing import List, Tuple
from config.game_config import GameConfig
from config.colors import Colors


class ConfettiPiece:
    """Paper confetti with gravity and air drag."""

    def __init__(self, screen_w: int, screen_h: int, burst_from_top: bool = True):
        self.screen_w = screen_w
        self.screen_h = screen_h
        if burst_from_top:
            self.x = random.uniform(0, screen_w)
            self.y = random.uniform(-40, -5)
            self.vx = random.uniform(-90, 90)
            self.vy = random.uniform(40, 160)
        else:
            self.x = random.uniform(screen_w * 0.2, screen_w * 0.8)
            self.y = random.uniform(screen_h * 0.15, screen_h * 0.45)
            angle = random.uniform(0, math.pi * 2)
            speed = random.uniform(80, 220)
            self.vx = math.cos(angle) * speed
            self.vy = math.sin(angle) * speed

        self.gravity = random.uniform(320, 480)
        self.rotation = random.uniform(0, math.pi * 2)
        self.spin = random.uniform(-9, 9)
        self.w = random.randint(5, 9)
        self.h = random.randint(8, 14)
        self.color = random.choice([
            (220, 55, 45), (45, 165, 85), (255, 210, 50),
            (70, 130, 230), (240, 120, 200), (255, 255, 255),
        ])
        self.life = random.uniform(4.0, 7.0)
        self.max_life = self.life

    def update(self, dt: float) -> bool:
        self.vy += self.gravity * dt
        self.vx *= 0.992
        self.vy *= 0.998
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.rotation += self.spin * dt
        self.life -= dt
        return self.life <= 0 or self.y > self.screen_h + 30

    def draw(self, surface: pygame.Surface):
        if self.life <= 0:
            return
        alpha = min(1.0, self.life / self.max_life)
        fade = int(255 * max(0.35, alpha))
        color = (
            int(self.color[0] * fade / 255),
            int(self.color[1] * fade / 255),
            int(self.color[2] * fade / 255),
        )
        piece = pygame.Surface((self.w, self.h), pygame.SRCALPHA)
        piece.fill(color)
        rotated = pygame.transform.rotate(piece, math.degrees(self.rotation))
        rect = rotated.get_rect(center=(int(self.x), int(self.y)))
        surface.blit(rotated, rect)


class FireworkSpark:
    """Single spark from a firework burst."""

    def __init__(self, x: float, y: float, color: Tuple[int, int, int]):
        angle = random.uniform(0, math.pi * 2)
        speed = random.uniform(120, 340)
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.color = color
        self.life = random.uniform(0.6, 1.4)
        self.max_life = self.life
        self.trail: List[Tuple[float, float]] = []

    def update(self, dt: float) -> bool:
        self.trail.append((self.x, self.y))
        if len(self.trail) > 6:
            self.trail.pop(0)
        self.vy += 280 * dt
        self.vx *= 0.97
        self.vy *= 0.97
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.life -= dt
        return self.life <= 0

    def draw(self, surface: pygame.Surface):
        if len(self.trail) >= 2:
            pygame.draw.lines(
                surface,
                tuple(c // 2 for c in self.color),
                False,
                [(int(px), int(py)) for px, py in self.trail],
                1,
            )
        fade = self.life / self.max_life
        radius = max(1, int(3 * fade))
        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), radius)


class VictoryCelebration:
    """
    Timed finale: confetti, fireworks, trophy, score, then return to menu.
    """

    TOTAL_DURATION = 12.0
    BURST_TIMES = (0.6, 1.8, 3.2, 5.0, 7.2, 9.0)

    def __init__(self):
        self.screen_w = GameConfig.SCREEN_W
        self.screen_h = GameConfig.SCREEN_H
        self.active = False
        self.finished = False
        self.elapsed = 0.0
        self.final_score = 0
        self.confetti: List[ConfettiPiece] = []
        self.sparks: List[FireworkSpark] = []
        self._bursts_done: set = set()
        self._confetti_timer = 0.0

    def start(self, final_score: int):
        self.active = True
        self.finished = False
        self.elapsed = 0.0
        self.final_score = final_score
        self.confetti = []
        self.sparks = []
        self._bursts_done = set()
        self._confetti_timer = 0.0
        for _ in range(80):
            self.confetti.append(ConfettiPiece(self.screen_w, self.screen_h))

    def skip_to_end(self):
        """Allow player to skip to the closing phase."""
        self.elapsed = max(self.elapsed, self.TOTAL_DURATION - 2.5)

    def update(self, dt_sec: float):
        if not self.active or self.finished:
            return

        self.elapsed += dt_sec
        self._confetti_timer += dt_sec

        if self._confetti_timer >= 0.08 and self.elapsed < 8.0:
            self._confetti_timer = 0.0
            for _ in range(4):
                self.confetti.append(ConfettiPiece(self.screen_w, self.screen_h))

        for t in self.BURST_TIMES:
            if self.elapsed >= t and t not in self._bursts_done:
                self._bursts_done.add(t)
                self._spawn_firework()

        self.confetti = [c for c in self.confetti if not c.update(dt_sec)]
        self.sparks = [s for s in self.sparks if not s.update(dt_sec)]

        if self.elapsed >= self.TOTAL_DURATION:
            self.finished = True
            self.active = False

    def _spawn_firework(self):
        x = random.uniform(self.screen_w * 0.15, self.screen_w * 0.85)
        y = random.uniform(self.screen_h * 0.12, self.screen_h * 0.42)
        palette = [
            (255, 200, 60), (255, 90, 50), (100, 200, 255),
            (255, 120, 180), (120, 255, 140),
        ]
        color = random.choice(palette)
        for _ in range(random.randint(35, 55)):
            self.sparks.append(FireworkSpark(x, y, color))
        for _ in range(12):
            self.confetti.append(ConfettiPiece(self.screen_w, self.screen_h, burst_from_top=False))

    def draw(self, surface: pygame.Surface):
        if not self.active and not self.finished:
            return

        overlay = pygame.Surface((self.screen_w, self.screen_h), pygame.SRCALPHA)
        pulse = 0.55 + 0.12 * math.sin(self.elapsed * 2.5)
        overlay.fill((5, 8, 18, int(170 * pulse)))
        surface.blit(overlay, (0, 0))

        for piece in self.confetti:
            piece.draw(surface)
        for spark in self.sparks:
            spark.draw(surface)

        self._draw_vignette_spotlight(surface)
        self._draw_trophy(surface)
        self._draw_messages(surface)

    def _draw_vignette_spotlight(self, surface: pygame.Surface):
        cx, cy = self.screen_w // 2, int(self.screen_h * 0.38)
        for radius, alpha in [(280, 18), (200, 28), (130, 40)]:
            glow = pygame.Surface((radius * 2, radius * 2), pygame.SRCALPHA)
            pygame.draw.circle(glow, (255, 230, 140, alpha), (radius, radius), radius)
            surface.blit(glow, (cx - radius, cy - radius), special_flags=pygame.BLEND_ADD)

    def _draw_trophy(self, surface: pygame.Surface):
        cx = self.screen_w // 2
        base_y = int(self.screen_h * 0.22)
        bob = math.sin(self.elapsed * 2.0) * 4
        y = base_y + int(bob)

        scale = min(1.0, self.elapsed / 1.2)
        gold = Colors.blend_colors((180, 140, 40), (255, 220, 80), 0.5 + 0.5 * math.sin(self.elapsed * 3))

        cup_w, cup_h = int(50 * scale), int(42 * scale)
        if cup_w < 8:
            return

        cup_rect = pygame.Rect(cx - cup_w // 2, y - cup_h, cup_w, cup_h)
        pygame.draw.ellipse(surface, gold, cup_rect)
        pygame.draw.ellipse(surface, (120, 90, 30), cup_rect, 2)
        pygame.draw.rect(
            surface, gold,
            (cx - cup_w // 4, y - 8, cup_w // 2, 14)
        )
        pygame.draw.rect(
            surface, (120, 90, 30),
            (cx - cup_w // 3, y + 4, cup_w * 2 // 3, 8), border_radius=2
        )
        pygame.draw.arc(
            surface, (255, 245, 200),
            (cx - cup_w // 2 + 6, y - cup_h + 4, cup_w - 12, cup_h // 2),
            math.pi * 1.1, math.pi * 1.6, 2
        )

    def _draw_messages(self, surface: pygame.Surface):
        title_font = pygame.font.SysFont("segoe ui", 42, bold=True)
        sub_font = pygame.font.SysFont("segoe ui", 20)
        small_font = pygame.font.SysFont("segoe ui", 16)

        if self.elapsed < 2.5:
            title = "YOU WIN!"
            subtitle = "All 3 stages conquered!"
        elif self.elapsed < 6.0:
            title = "LEGENDARY!"
            subtitle = f"Final score: {self.final_score:,}"
        elif self.elapsed < 9.5:
            title = "CHAMPION"
            subtitle = "Thanks for playing!"
        else:
            title = "See you soon"
            subtitle = "Returning to main menu..."

        cx = self.screen_w // 2
        cy = int(self.screen_h * 0.52)

        panel_w, panel_h = 520, 130
        panel = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        panel.fill((20, 28, 42, 210))
        pygame.draw.rect(panel, (90, 110, 150, 200), panel.get_rect(), 2, border_radius=10)
        surface.blit(panel, (cx - panel_w // 2, cy - 20))

        title_surf = title_font.render(title, True, Colors.TEXT_WIN)
        title_rect = title_surf.get_rect(center=(cx, cy + 10))
        shadow = title_font.render(title, True, (20, 60, 30))
        surface.blit(shadow, (title_rect.x + 2, title_rect.y + 2))
        surface.blit(title_surf, title_rect)

        sub_surf = sub_font.render(subtitle, True, Colors.TEXT_LIGHT)
        surface.blit(sub_surf, sub_surf.get_rect(center=(cx, cy + 52)))

        if self.elapsed < self.TOTAL_DURATION - 1.0:
            hint = small_font.render("Enter or Space to continue", True, (150, 160, 180))
        else:
            progress = (self.elapsed - (self.TOTAL_DURATION - 1.0))
            hint = small_font.render("Closing...", True, (150, 160, 180))
        surface.blit(hint, hint.get_rect(center=(cx, cy + 82)))

        bar_w = int(400 * min(1.0, self.elapsed / self.TOTAL_DURATION))
        bar_y = self.screen_h - 36
        pygame.draw.rect(surface, (40, 50, 70), (cx - 200, bar_y, 400, 6), border_radius=3)
        if bar_w > 0:
            pygame.draw.rect(surface, Colors.TEXT_WIN, (cx - 200, bar_y, bar_w, 6), border_radius=3)
