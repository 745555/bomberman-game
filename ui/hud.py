"""
HUD (Heads-Up Display)
Clean bottom bar: player stats, active powers, stage info.
"""

import pygame
import math
from typing import List, Tuple, Optional
from config.game_config import GameConfig
from config.colors import Colors
from game.core.game_state import GameState


class HUD:
    """Heads-Up Display for game information"""

    # Ability slot definitions: (id, label, color, max_duration_ms or 0 for toggle/cooldown)
    ABILITY_SLOTS = [
        ("shield", "Shield", Colors.SHIELD, GameConfig.SHIELD_DURATION),
        ("speed", "Speed", Colors.SPEED, GameConfig.SPEED_BOOST_DURATION),
        ("double", "2x", Colors.DOUBLE_SCORE, GameConfig.DOUBLE_SCORE_DURATION),
        ("slow_enemy", "Slow", Colors.SLOW_ENEMY, GameConfig.SLOW_ENEMY_DURATION),
        ("time_slow", "E", Colors.POWER, GameConfig.SLOW_DURATION),
    ]

    def __init__(self, game_engine):
        self.game_engine = game_engine
        self._init_fonts()
        self.margin = GameConfig.HUD_MARGIN

    def _init_fonts(self):
        self.font_label = pygame.font.SysFont("segoe ui", max(9, GameConfig.FONT_SIZE_SMALL - 1), bold=True)
        self.font_value = pygame.font.SysFont("segoe ui", GameConfig.FONT_SIZE_MEDIUM, bold=True)
        self.font_tiny = pygame.font.SysFont("segoe ui", max(8, GameConfig.FONT_SIZE_SMALL - 2))
        self.font_large = pygame.font.SysFont("segoe ui", GameConfig.FONT_SIZE_LARGE)
        self.font_medium = pygame.font.SysFont("segoe ui", GameConfig.FONT_SIZE_MEDIUM)
        self.font_small = pygame.font.SysFont("segoe ui", GameConfig.FONT_SIZE_SMALL)

    @property
    def hud_rect(self) -> pygame.Rect:
        return pygame.Rect(
            0, GameConfig.SCREEN_H - GameConfig.HUD_HEIGHT,
            GameConfig.SCREEN_W, GameConfig.HUD_HEIGHT,
        )

    def draw(self, surface):
        """Draw the HUD bar."""
        rect = self.hud_rect
        self._draw_background(surface, rect)

        stats_h = max(24, int(rect.height * 0.46))
        powers_h = max(22, rect.height - stats_h - 6)
        stats_y = rect.top + 4
        powers_y = rect.top + stats_h + 2

        right_w = min(118, int(rect.width * 0.14))
        center_w = rect.width - right_w - self.margin * 2

        self._draw_stats_row(surface, pygame.Rect(
            self.margin, stats_y,
            center_w, stats_h - 4,
        ))
        self._draw_abilities_row(surface, pygame.Rect(
            self.margin, powers_y,
            center_w, powers_h - 2,
        ))
        self._draw_stage_panel(surface, pygame.Rect(
            rect.right - right_w - self.margin, stats_y,
            right_w, rect.height - 8,
        ))

        self._draw_game_state_messages(surface)

    def _draw_background(self, surface, rect: pygame.Rect):
        """Layered HUD panel with top accent."""
        pygame.draw.rect(surface, (14, 20, 30), rect)
        grad = pygame.Surface((rect.width, rect.height))
        for y in range(rect.height):
            t = y / max(1, rect.height - 1)
            c = Colors.blend_colors((22, 30, 44), (32, 42, 58), t * 0.65)
            pygame.draw.line(grad, c, (0, y), (rect.width, y))
        surface.blit(grad, rect.topleft)
        pygame.draw.line(surface, (55, 75, 105), (rect.left, rect.top), (rect.right, rect.top), 1)
        pygame.draw.line(surface, Colors.blend_colors(Colors.DOUBLE_SCORE, (90, 110, 140), 0.5),
                        (rect.left + 8, rect.top), (rect.right - 8, rect.top), 2)

    def _draw_chip(self, surface, rect: pygame.Rect, label: str, value: str,
                   accent: Tuple[int, int, int], icon_drawer=None):
        """Stat chip: label on top, value + optional icon."""
        bg = Colors.blend_colors((18, 24, 34), accent, 0.12)
        pygame.draw.rect(surface, bg, rect, border_radius=5)
        pygame.draw.rect(surface, Colors.blend_colors(accent, (60, 70, 90), 0.4), rect, 1, border_radius=5)

        lbl = self.font_label.render(label, True, (160, 170, 190))
        surface.blit(lbl, (rect.x + 6, rect.y + 2))

        val = self.font_value.render(value, True, Colors.TEXT_LIGHT)
        val_y = rect.y + max(12, rect.height - 16)
        surface.blit(val, (rect.x + 6, val_y))
        if icon_drawer:
            icon_drawer(surface, rect.right - 16, val_y + 6)

    def _draw_stats_row(self, surface, area: pygame.Rect):
        if not self.game_engine.player:
            return

        player = self.game_engine.player
        has_key = getattr(self.game_engine, 'has_key', False)
        gap = 6
        chip_count = 5
        chip_w = max(58, (area.width - gap * (chip_count - 1)) // chip_count)
        chip_h = area.height

        chips = [
            ("SCORE", f"{player.score:,}", Colors.DOUBLE_SCORE, None),
            ("LIVES", str(player.lives), Colors.HEART, lambda s, cx, cy: self._draw_hearts(s, cx, cy, player.lives)),
            ("BOMBS", f"{player.placed_bombs}/{player.max_bombs}", Colors.BOMB_INNER,
             lambda s, cx, cy: self._draw_bomb_dots(s, cx, cy, player.placed_bombs, player.max_bombs)),
            ("BLAST", str(player.bomb_power), Colors.BOMB_WARNING, None),
            ("KEY", "OK" if has_key else "FIND", Colors.DOUBLE_SCORE if has_key else (90, 95, 110),
             lambda s, cx, cy: self._draw_key_icon(s, cx, cy, has_key)),
        ]

        x = area.x
        for label, value, accent, icon_fn in chips:
            chip_rect = pygame.Rect(x, area.y, chip_w, chip_h)
            self._draw_chip(surface, chip_rect, label, value, accent, icon_fn)
            x += chip_w + gap

    def _draw_hearts(self, surface, cx: int, cy: int, lives: int):
        for i in range(min(lives, 3)):
            hx = cx - (min(lives, 3) - 1) * 7 + i * 14
            self._draw_heart(surface, hx, cy, Colors.HEART)

    def _draw_heart(self, surface, cx: int, cy: int, color: Tuple[int, int, int]):
        pygame.draw.circle(surface, color, (cx - 3, cy - 2), 4)
        pygame.draw.circle(surface, color, (cx + 3, cy - 2), 4)
        pygame.draw.polygon(surface, color, [(cx - 7, cy - 1), (cx + 7, cy - 1), (cx, cy + 6)])

    def _draw_bomb_dots(self, surface, cx: int, cy: int, placed: int, maximum: int):
        for i in range(maximum):
            bx = cx - (maximum - 1) * 6 + i * 12
            filled = i < (maximum - placed)
            col = Colors.BOMB_INNER if filled else (50, 55, 65)
            pygame.draw.circle(surface, col, (bx, cy), 5)
            pygame.draw.circle(surface, (30, 30, 30), (bx, cy), 5, 1)

    def _draw_key_icon(self, surface, cx: int, cy: int, has_key: bool):
        col = (255, 215, 0) if has_key else (70, 75, 85)
        pygame.draw.circle(surface, col, (cx - 6, cy), 4, 1)
        pygame.draw.line(surface, col, (cx - 2, cy), (cx + 8, cy), 2)
        if has_key:
            pygame.draw.circle(surface, (255, 245, 180), (cx + 2, cy - 4), 2)

    def _draw_abilities_row(self, surface, area: pygame.Rect):
        """Power slots — always visible; active ones show timer bars."""
        if not self.game_engine.player:
            return

        player = self.game_engine.player
        slot_count = len(self.ABILITY_SLOTS)
        gap = 5
        slot_w = max(48, (area.width - gap * (slot_count - 1)) // slot_count)
        slot_h = area.height

        x = area.x
        for slot_id, label, color, max_ms in self.ABILITY_SLOTS:
            slot_rect = pygame.Rect(x, area.y, slot_w, slot_h)
            progress, active, status = self._get_ability_state(slot_id, player, max_ms)
            self._draw_ability_slot(surface, slot_rect, label, color, progress, active, status)
            x += slot_w + gap

    def _get_ability_state(self, slot_id: str, player, max_ms: int) -> Tuple[float, bool, str]:
        """Return (progress 0-1, is_active, status text)."""
        ge = self.game_engine

        if slot_id == "shield":
            if player.active_powers['shield']:
                t = player.active_powers['shield_timer']
                return t / max_ms, True, f"{t / 1000:.0f}s"
            return 0.0, False, "—"

        if slot_id == "speed":
            if player.active_powers['speed_boost']:
                t = player.active_powers['speed_boost_timer']
                return t / max_ms, True, f"{t / 1000:.0f}s"
            return 0.0, False, "—"

        if slot_id == "double":
            if player.active_powers['double_score']:
                t = player.active_powers['double_score_timer']
                return t / max_ms, True, f"{t / 1000:.0f}s"
            return 0.0, False, "—"

        if slot_id == "slow_enemy":
            if ge.slow_enemies_active:
                t = ge.slow_enemies_timer
                return t / max_ms, True, f"{t / 1000:.0f}s"
            return 0.0, False, "Q"

        if slot_id == "time_slow":
            if ge.slow_remaining > 0:
                return ge.slow_remaining / GameConfig.SLOW_DURATION, True, f"{ge.slow_remaining / 1000:.0f}s"
            if ge.slow_cooldown > 0:
                prog = 1.0 - (ge.slow_cooldown / GameConfig.SLOW_COOLDOWN)
                return prog, False, "CD"
            return 1.0, False, "READY"

        return 0.0, False, "—"

    def _draw_ability_slot(self, surface, rect: pygame.Rect, label: str,
                           color: Tuple[int, int, int], progress: float,
                           active: bool, status: str):
        bg = (16, 22, 32) if not active else Colors.blend_colors((16, 22, 32), color, 0.25)
        border = color if active else (55, 65, 80)
        if status == "READY":
            border = (80, 200, 100)

        pygame.draw.rect(surface, bg, rect, border_radius=4)
        pygame.draw.rect(surface, border, rect, 1, border_radius=4)

        bar_rect = pygame.Rect(rect.x + 3, rect.bottom - 5, rect.width - 6, 3)
        pygame.draw.rect(surface, (35, 42, 55), bar_rect, border_radius=2)
        fill_w = int((bar_rect.width - 1) * max(0.0, min(1.0, progress)))
        if fill_w > 0:
            fill_col = color if active else (
                (90, 160, 100) if status == "READY" else (70, 80, 95)
            )
            pygame.draw.rect(
                surface, fill_col,
                pygame.Rect(bar_rect.x, bar_rect.y, fill_w, bar_rect.height),
                border_radius=2,
            )

        cx, cy = rect.centerx, rect.centery - 3
        self._draw_hud_powerup_icon(surface, label, cx, cy, color if active else (100, 110, 125))

        lbl = self.font_tiny.render(label, True, (180, 190, 210) if active else (110, 118, 135))
        surface.blit(lbl, (rect.x + 4, rect.y + 2))

        stat_col = color if active else ((120, 220, 130) if status == "READY" else (100, 108, 125))
        stat = self.font_tiny.render(status, True, stat_col)
        surface.blit(stat, (rect.right - stat.get_width() - 4, rect.y + 2))

    def _draw_hud_powerup_icon(self, surface, label: str, cx: int, cy: int,
                              color: Tuple[int, int, int]):
        name_map = {
            "Shield": "Shield", "Speed": "Speed", "2x": "2x Score",
            "Slow": "Slow Enemies", "E": "Time Slow",
        }
        name = name_map.get(label, label)
        if name == "Shield":
            shield_pts = [
                (cx - 5, cy - 5), (cx + 5, cy - 5),
                (cx + 5, cy - 1), (cx, cy + 5), (cx - 5, cy - 1),
            ]
            pygame.draw.polygon(surface, Colors.blend_colors(color, (20, 40, 80), 0.5), shield_pts)
            pygame.draw.polygon(surface, color, shield_pts, 1)
        elif name == "Speed":
            bolt = [(cx + 1, cy - 5), (cx - 3, cy), (cx - 1, cy),
                    (cx - 2, cy + 5), (cx + 3, cy), (cx + 1, cy)]
            pygame.draw.polygon(surface, color, bolt)
        elif name == "2x Score":
            txt = self.font_tiny.render("2x", True, color)
            surface.blit(txt, txt.get_rect(center=(cx, cy)))
        elif name == "Slow Enemies":
            for angle in [0, math.pi / 3, 2 * math.pi / 3]:
                dx, dy = 4 * math.cos(angle), 4 * math.sin(angle)
                pygame.draw.line(surface, color, (cx - dx, cy - dy), (cx + dx, cy + dy), 1)
        elif name == "Time Slow":
            pygame.draw.circle(surface, color, (cx, cy), 5, 1)
            pygame.draw.line(surface, color, (cx, cy), (cx, cy - 3), 1)
            pygame.draw.line(surface, color, (cx, cy), (cx + 2, cy), 1)

    def _draw_stage_panel(self, surface, rect: pygame.Rect):
        """Stage progress and remaining enemies."""
        stage = self.game_engine.stage
        max_stages = GameConfig.MAX_STAGES
        theme = Colors.get_stage_theme_color(stage)

        pygame.draw.rect(surface, (18, 24, 34), rect, border_radius=6)
        pygame.draw.rect(surface, theme, rect, 2, border_radius=6)

        title = self.font_label.render("STAGE", True, (150, 160, 180))
        surface.blit(title, (rect.centerx - title.get_width() // 2, rect.y + 6))

        stage_txt = self.font_value.render(f"{stage} / {max_stages}", True, Colors.TEXT_LIGHT)
        surface.blit(stage_txt, stage_txt.get_rect(center=(rect.centerx, rect.y + 26)))

        bar_y = rect.y + 40
        bar_w = rect.width - 16
        pygame.draw.rect(surface, (40, 48, 60), (rect.x + 8, bar_y, bar_w, 6), border_radius=3)
        fill = int(bar_w * (stage / max_stages))
        if fill > 0:
            pygame.draw.rect(surface, theme, (rect.x + 8, bar_y, fill, 6), border_radius=3)

        if self.game_engine.enemies:
            alive = sum(1 for e in self.game_engine.enemies if e.alive)
            enemy_lbl = self.font_tiny.render("ENEMIES", True, (130, 140, 160))
            surface.blit(enemy_lbl, (rect.centerx - enemy_lbl.get_width() // 2, bar_y + 12))
            enemy_val = self.font_value.render(str(alive), True, Colors.ENEMY_MAIN)
            surface.blit(enemy_val, enemy_val.get_rect(center=(rect.centerx, bar_y + 28)))

    # --- Full-screen state overlays (unchanged behaviour) ---

    def _draw_game_state_messages(self, surface):
        if self.game_engine.state == GameState.STAGE_CLEAR:
            self._draw_stage_clear_message(surface)
        elif self.game_engine.state == GameState.WIN:
            celebration = getattr(self.game_engine, 'victory_celebration', None)
            if not celebration or not celebration.active:
                self._draw_win_message(surface)
        elif self.game_engine.state == GameState.LOSE:
            self._draw_lose_message(surface)
        elif self.game_engine.state == GameState.PAUSED:
            self._draw_pause_message(surface)

    def _draw_pause_message(self, surface):
        overlay = pygame.Surface((GameConfig.SCREEN_W, GameConfig.SCREEN_H))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))

        title_surface = self.font_large.render("PAUSE", True, Colors.TEXT_WARNING)
        title_rect = title_surface.get_rect(center=(GameConfig.SCREEN_W // 2, GameConfig.SCREEN_H // 2 - 30))
        surface.blit(title_surface, title_rect)

        prompt_surface = self.font_medium.render("Press ESCAPE to resume", True, Colors.TEXT_LIGHT)
        prompt_rect = prompt_surface.get_rect(center=(GameConfig.SCREEN_W // 2, GameConfig.SCREEN_H // 2 + 15))
        surface.blit(prompt_surface, prompt_rect)

    def _draw_stage_clear_message(self, surface):
        overlay = pygame.Surface((GameConfig.SCREEN_W, GameConfig.SCREEN_H))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))

        title_surface = self.font_large.render("STAGE CLEAR!", True, Colors.TEXT_WIN)
        title_rect = title_surface.get_rect(center=(GameConfig.SCREEN_W // 2, GameConfig.SCREEN_H // 2 - 50))
        surface.blit(title_surface, title_rect)

        if self.game_engine.player:
            score_text = f"Score: {self.game_engine.player.score:,}"
            score_surface = self.font_medium.render(score_text, True, Colors.TEXT_LIGHT)
            score_rect = score_surface.get_rect(center=(GameConfig.SCREEN_W // 2, GameConfig.SCREEN_H // 2))
            surface.blit(score_surface, score_rect)

        continue_surface = self.font_medium.render("Press ENTER to continue", True, Colors.TEXT_LIGHT)
        continue_rect = continue_surface.get_rect(center=(GameConfig.SCREEN_W // 2, GameConfig.SCREEN_H // 2 + 50))
        surface.blit(continue_surface, continue_rect)

    def _draw_win_message(self, surface):
        overlay = pygame.Surface((GameConfig.SCREEN_W, GameConfig.SCREEN_H))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))

        title_surface = self.font_large.render("YOU WIN!", True, Colors.TEXT_WIN)
        title_rect = title_surface.get_rect(center=(GameConfig.SCREEN_W // 2, GameConfig.SCREEN_H // 2 - 50))
        surface.blit(title_surface, title_rect)

        if self.game_engine.player:
            score_text = f"Final Score: {self.game_engine.player.score:,}"
            score_surface = self.font_medium.render(score_text, True, Colors.TEXT_LIGHT)
            score_rect = score_surface.get_rect(center=(GameConfig.SCREEN_W // 2, GameConfig.SCREEN_H // 2))
            surface.blit(score_surface, score_rect)

        restart_surface = self.font_medium.render("Press R to play again", True, Colors.TEXT_LIGHT)
        restart_rect = restart_surface.get_rect(center=(GameConfig.SCREEN_W // 2, GameConfig.SCREEN_H // 2 + 50))
        surface.blit(restart_surface, restart_rect)

    def _draw_lose_message(self, surface):
        overlay = pygame.Surface((GameConfig.SCREEN_W, GameConfig.SCREEN_H))
        overlay.set_alpha(128)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))

        title_surface = self.font_large.render("GAME OVER", True, Colors.TEXT_LOSE)
        title_rect = title_surface.get_rect(center=(GameConfig.SCREEN_W // 2, GameConfig.SCREEN_H // 2 - 50))
        surface.blit(title_surface, title_rect)

        if self.game_engine.player:
            score_text = f"Final Score: {self.game_engine.player.score:,}"
            score_surface = self.font_medium.render(score_text, True, Colors.TEXT_LIGHT)
            score_rect = score_surface.get_rect(center=(GameConfig.SCREEN_W // 2, GameConfig.SCREEN_H // 2))
            surface.blit(score_surface, score_rect)

        restart_surface = self.font_medium.render("Press R to try again", True, Colors.TEXT_LIGHT)
        restart_rect = restart_surface.get_rect(center=(GameConfig.SCREEN_W // 2, GameConfig.SCREEN_H // 2 + 50))
        surface.blit(restart_surface, restart_rect)

    def get_hud_height(self) -> int:
        return GameConfig.HUD_HEIGHT

    def is_hud_area(self, pos: tuple) -> bool:
        return self.hud_rect.collidepoint(pos)
