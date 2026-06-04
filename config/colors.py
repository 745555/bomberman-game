"""
Color Configuration
Defines all color schemes used in the game
"""

from dataclasses import dataclass
from typing import Tuple


@dataclass
class Colors:
    """Game color palette"""
    
    # Background colors - Beautiful gradient-inspired dark theme
    BG: Tuple[int, int, int] = (15, 25, 35)
    HUD_BG: Tuple[int, int, int] = (25, 35, 50)
    
    # Wall and box colors - Enhanced with gradients
    WALL_MAIN: Tuple[int, int, int] = (45, 65, 85)
    WALL_BORDER: Tuple[int, int, int] = (65, 85, 105)
    WALL_HIGHLIGHT: Tuple[int, int, int] = (85, 105, 125)
    WALL_SHADOW: Tuple[int, int, int] = (25, 35, 45)
    
    # Beautiful wooden box colors with gradients
    BOX_MAIN: Tuple[int, int, int] = (180, 120, 60)
    BOX_BORDER: Tuple[int, int, int] = (140, 90, 40)
    BOX_HIGHLIGHT: Tuple[int, int, int] = (220, 160, 90)
    BOX_SHADOW: Tuple[int, int, int] = (120, 70, 30)
    
    # Enhanced floor colors with subtle gradients
    FLOOR_MAIN: Tuple[int, int, int] = (50, 100, 60)
    FLOOR_BORDER: Tuple[int, int, int] = (35, 75, 45)
    FLOOR_HIGHLIGHT: Tuple[int, int, int] = (65, 120, 75)
    FLOOR_SHADOW: Tuple[int, int, int] = (30, 60, 40)
    
    # Player colors
    PLAYER_MAIN: Tuple[int, int, int] = (80, 160, 255)
    PLAYER_BORDER: Tuple[int, int, int] = (40, 100, 200)
    PLAYER_CAPE: Tuple[int, int, int] = (200, 50, 100)
    
    # Enemy colors
    ENEMY_MAIN: Tuple[int, int, int] = (220, 80, 80)
    ENEMY_BORDER: Tuple[int, int, int] = (150, 40, 40)
    ENEMY_EYE: Tuple[int, int, int] = (255, 50, 50)
    ENEMY_SLOWED: Tuple[int, int, int] = (100, 100, 200)
    
    # Bomb colors
    BOMB_OUTER: Tuple[int, int, int] = (30, 30, 30)
    BOMB_INNER: Tuple[int, int, int] = (200, 50, 50)
    BOMB_WARNING: Tuple[int, int, int] = (255, 50, 50)
    
    # Explosion colors
    EXPLOSION_INNER: Tuple[int, int, int] = (255, 240, 100)
    EXPLOSION_OUTER: Tuple[int, int, int] = (255, 100, 30)
    
    # Text colors
    TEXT_LIGHT: Tuple[int, int, int] = (230, 230, 230)
    TEXT_WIN: Tuple[int, int, int] = (120, 255, 120)
    TEXT_LOSE: Tuple[int, int, int] = (255, 100, 100)
    TEXT_WARNING: Tuple[int, int, int] = (255, 255, 100)
    
    # Power-up colors
    SHIELD: Tuple[int, int, int] = (100, 150, 255)
    SPEED: Tuple[int, int, int] = (255, 200, 50)
    POWER: Tuple[int, int, int] = (255, 100, 200)
    HEART: Tuple[int, int, int] = (255, 80, 80)
    DOUBLE_SCORE: Tuple[int, int, int] = (255, 215, 0)
    SLOW_ENEMY: Tuple[int, int, int] = (150, 100, 255)
    
    # Card colors
    CARD_SHIELD: Tuple[int, int, int] = (100, 150, 255)
    CARD_BOMB_POWER: Tuple[int, int, int] = (255, 100, 50)
    CARD_EXTRA_BOMB: Tuple[int, int, int] = (255, 200, 50)
    CARD_SPEED: Tuple[int, int, int] = (255, 255, 100)
    CARD_HEART: Tuple[int, int, int] = (255, 50, 50)
    CARD_DOUBLE_SCORE: Tuple[int, int, int] = (255, 215, 0)
    CARD_SLOW_ENEMY: Tuple[int, int, int] = (150, 100, 255)
    
    # UI colors
    UI_BUTTON_NORMAL: Tuple[int, int, int] = (70, 70, 200)
    UI_BUTTON_HOVER: Tuple[int, int, int] = (90, 90, 220)
    UI_BUTTON_PRESSED: Tuple[int, int, int] = (50, 50, 180)
    UI_BUTTON_BORDER: Tuple[int, int, int] = (150, 150, 255)
    
    UI_SLIDER_BG: Tuple[int, int, int] = (50, 50, 50)
    UI_SLIDER_FILL: Tuple[int, int, int] = (100, 200, 100)
    UI_SLIDER_BORDER: Tuple[int, int, int] = (150, 150, 150)
    
    UI_MUTE_OFF: Tuple[int, int, int] = (100, 200, 100)
    UI_MUTE_ON: Tuple[int, int, int] = (100, 100, 100)
    UI_BORDER: Tuple[int, int, int] = (200, 200, 200)
    
    # Particle colors
    PARTICLE_SCORE: Tuple[int, int, int] = (255, 215, 0)
    PARTICLE_DEATH: Tuple[int, int, int] = (255, 50, 50)
    PARTICLE_CARD: Tuple[int, int, int] = (255, 215, 0)
    PARTICLE_EXPLOSION: Tuple[int, int, int] = (255, 100, 30)
    PARTICLE_GAME_OVER: Tuple[int, int, int] = (100, 100, 100)
    
    # Effect colors
    FLASH_WHITE: Tuple[int, int, int] = (255, 255, 255)
    SHIELD_GLOW: Tuple[int, int, int] = (100, 150, 255)
    SPEED_GLOW: Tuple[int, int, int] = (255, 200, 50)
    
    # Stage progression colors
    STAGE_1_THEME: Tuple[int, int, int] = (100, 200, 100)
    STAGE_2_THEME: Tuple[int, int, int] = (200, 150, 100)
    STAGE_3_THEME: Tuple[int, int, int] = (150, 100, 200)
    BOSS_THEME: Tuple[int, int, int] = (200, 50, 50)
    
    @classmethod
    def get_card_color(cls, card_type: str) -> Tuple[int, int, int]:
        """Get color for card type"""
        color_map = {
            'shield': cls.CARD_SHIELD,
            'bomb_power': cls.CARD_BOMB_POWER,
            'extra_bomb': cls.CARD_EXTRA_BOMB,
            'speed': cls.CARD_SPEED,
            'heart': cls.CARD_HEART,
            'double_score': cls.CARD_DOUBLE_SCORE,
            'slow_enemy': cls.CARD_SLOW_ENEMY
        }
        return color_map.get(card_type, cls.CARD_SHIELD)
    
    @classmethod
    def get_stage_theme_color(cls, stage: int) -> Tuple[int, int, int]:
        """Get theme color for stage"""
        if stage == 1:
            return cls.STAGE_1_THEME
        elif stage == 2:
            return cls.STAGE_2_THEME
        elif stage == 3:
            return cls.STAGE_3_THEME
        elif stage >= 5:  # Boss stage
            return cls.BOSS_THEME
        else:
            return cls.STAGE_1_THEME
    
    @classmethod
    def get_particle_color(cls, particle_type: str) -> Tuple[int, int, int]:
        """Get color for particle type"""
        color_map = {
            'score': cls.PARTICLE_SCORE,
            'death': cls.PARTICLE_DEATH,
            'card': cls.PARTICLE_CARD,
            'explosion': cls.PARTICLE_EXPLOSION,
            'game_over': cls.PARTICLE_GAME_OVER
        }
        return color_map.get(particle_type, cls.PARTICLE_EXPLOSION)
    
    @classmethod
    def get_ui_button_color(cls, state: str) -> Tuple[int, int, int]:
        """Get button color based on state"""
        color_map = {
            'normal': cls.UI_BUTTON_NORMAL,
            'hover': cls.UI_BUTTON_HOVER,
            'pressed': cls.UI_BUTTON_PRESSED
        }
        return color_map.get(state, cls.UI_BUTTON_NORMAL)
    
    @classmethod
    def adjust_brightness(cls, color: Tuple[int, int, int], factor: float) -> Tuple[int, int, int]:
        """Adjust brightness of a color"""
        r, g, b = color
        r = max(0, min(255, int(r * factor)))
        g = max(0, min(255, int(g * factor)))
        b = max(0, min(255, int(b * factor)))
        return (r, g, b)
    
    @classmethod
    def blend_colors(cls, color1: Tuple[int, int, int], 
                     color2: Tuple[int, int, int], 
                     ratio: float) -> Tuple[int, int, int]:
        """Blend two colors"""
        ratio = max(0.0, min(1.0, ratio))
        r = int(color1[0] * (1 - ratio) + color2[0] * ratio)
        g = int(color1[1] * (1 - ratio) + color2[1] * ratio)
        b = int(color1[2] * (1 - ratio) + color2[2] * ratio)
        return (r, g, b)
    
    @classmethod
    def create_gradient(cls, start_color: Tuple[int, int, int],
                        end_color: Tuple[int, int, int],
                        steps: int) -> list:
        """Create gradient colors"""
        gradient = []
        for i in range(steps):
            ratio = i / (steps - 1) if steps > 1 else 0
            color = cls.blend_colors(start_color, end_color, ratio)
            gradient.append(color)
        return gradient
