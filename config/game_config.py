"""
Game Configuration
Central configuration for all game settings
"""

from dataclasses import dataclass
from typing import Tuple
from config.colors import Colors


@dataclass
class GameConfig:
    """Central game configuration"""
    
    # Grid settings
    TILE_SIZE: int = 60
    COLS: int = 15
    ROWS: int = 13
    SCREEN_W: int = COLS * TILE_SIZE
    SCREEN_H: int = ROWS * TILE_SIZE + 80  # Increased for card bar
    
    # Performance
    FPS: int = 60
    
    # Bomb settings
    BOMB_BLAST_RANGE: int = 2
    BOMB_FUSE_MIN: int = 2000
    BOMB_FUSE_MAX: int = 3000
    
    # Player settings
    PLAYER_MOVE_COOLDOWN: int = 140
    PLAYER_START_POS: Tuple[int, int] = (1, 1)
    
    # Enemy settings
    ENEMY_START_POS: Tuple[int, int] = (COLS - 2, ROWS - 2)
    ENEMY_THINK_TIME: Tuple[int, int] = (350, 700)
    MAX_STAGES: int = 3
    
    # Box and card settings
    BOX_CHANCE_BASE: float = 0.42
    BOX_CHANCE_PER_STAGE: float = 0.028
    CARD_DROP_CHANCE: float = 0.35  # 35% chance of card from box
    
    # Power-up durations
    SLOW_DURATION: int = 3500
    SLOW_COOLDOWN: int = 8000
    SLOW_STRENGTH: float = 0.35
    SHIELD_DURATION: int = 10000  # Shield lasts 10 seconds
    SPEED_BOOST_DURATION: int = 8000
    DOUBLE_SCORE_DURATION: int = 10000
    SLOW_ENEMY_DURATION: int = 5000
    
    # Colors
    Colors = Colors
    
    # Game constants
    MAX_BOMBS: int = 3
    MAX_BOMB_POWER: int = 4
    MAX_LIVES: int = 3
    
    # Animation and effects
    PARTICLE_COUNT_EXPLOSION: int = 5
    PARTICLE_COUNT_DEATH: int = 8
    PARTICLE_COUNT_CARD: int = 10
    PARTICLE_COUNT_GAME_OVER: int = 20
    
    # Screen shake
    SCREEN_SHAKE_EXPLOSION: float = 0.2
    SCREEN_SHAKE_DEATH: float = 0.25
    SCREEN_SHAKE_DAMAGE: float = 0.15
    
    # Flash effects
    FLASH_POWERUP: float = 0.3
    
    # Sound cooldowns
    MOVE_SOUND_COOLDOWN: int = 150
    
    # UI settings
    FONT_SIZE_LARGE: int = 18
    FONT_SIZE_MEDIUM: int = 14
    FONT_SIZE_SMALL: int = 12
    
    # HUD layout
    HUD_HEIGHT: int = 80
    HUD_MARGIN: int = 10
    
    # Button sizes
    BUTTON_WIDTH: int = 120
    BUTTON_HEIGHT: int = 40
    BUTTON_MARGIN: int = 10
    
    # Slider settings
    SLIDER_WIDTH: int = 150
    SLIDER_HEIGHT: int = 8
    SLIDER_MARGIN: int = 5

    # Base tile size before display fitting (used by fit_to_display)
    BASE_TILE_SIZE: int = 60

    @classmethod
    def refresh_screen_dimensions(cls) -> None:
        """Recalculate pixel size from grid and HUD after TILE_SIZE changes."""
        cls.SCREEN_W = cls.COLS * cls.TILE_SIZE
        cls.SCREEN_H = cls.ROWS * cls.TILE_SIZE + cls.HUD_HEIGHT
        cls.ENEMY_START_POS = (cls.COLS - 2, cls.ROWS - 2)

    @classmethod
    def fit_to_display(cls, margin_w: int = 48, margin_h: int = 110) -> None:
        """
        Shrink tiles/UI so the full window (title bar + HUD) fits on screen.
        Call once after pygame.display.init().
        """
        import pygame

        if not pygame.display.get_init():
            pygame.display.init()

        info = pygame.display.Info()
        avail_w = max(640, info.current_w - margin_w)
        avail_h = max(480, info.current_h - margin_h)

        base_tile = cls.BASE_TILE_SIZE
        base_w = cls.COLS * base_tile
        base_h = cls.ROWS * base_tile + 80

        scale = min(avail_w / base_w, avail_h / base_h, 1.0)
        if scale < 0.98:
            cls.TILE_SIZE = max(32, int(base_tile * scale))
            cls.HUD_HEIGHT = max(58, int(80 * scale))
            ui_scale = cls.TILE_SIZE / base_tile
            cls.FONT_SIZE_LARGE = max(13, int(18 * ui_scale))
            cls.FONT_SIZE_MEDIUM = max(11, int(14 * ui_scale))
            cls.FONT_SIZE_SMALL = max(10, int(12 * ui_scale))
            cls.BUTTON_WIDTH = max(90, int(120 * ui_scale))
            cls.BUTTON_HEIGHT = max(32, int(40 * ui_scale))

        cls.refresh_screen_dimensions()

    @classmethod
    def get_box_probability_for_stage(cls, stage: int) -> float:
        """Calculate box probability for given stage"""
        return cls.BOX_CHANCE_BASE + (stage - 1) * cls.BOX_CHANCE_PER_STAGE
    
    @classmethod
    def get_enemy_think_range(cls, stage: int) -> Tuple[int, int]:
        """Get enemy think time range for stage"""
        t = stage - 1
        lo = max(160, 280 - t * 32)
        hi = max(300, 650 - t * 38)
        return (lo, hi)
    
    @classmethod
    def get_card_drop_chance(cls) -> float:
        """Get card drop chance"""
        return cls.CARD_DROP_CHANCE
    
    @classmethod
    def get_max_enemies_for_stage(cls, stage: int) -> int:
        """Get maximum enemies for stage"""
        return min(2 + stage // 2, 8)
    
    @classmethod
    def get_stage_music(cls, stage: int) -> str:
        """Get music track for stage"""
        if stage == 1:
            return "music/stage_1_music.mp3"
        elif stage == 2:
            return "music/stage_2_music.mp3"
        elif stage == 3:
            return "music/stage_3_music.mp3"
        elif stage >= cls.MAX_STAGES:
            return "music/boss_music.mp3"
        else:
            return "music/stage_1_music.mp3"
    
    @classmethod
    def validate_config(cls) -> bool:
        """Validate configuration values"""
        errors = []
        
        if cls.TILE_SIZE <= 0:
            errors.append("TILE_SIZE must be positive")
        if cls.COLS <= 0 or cls.ROWS <= 0:
            errors.append("Grid dimensions must be positive")
        if cls.FPS <= 0:
            errors.append("FPS must be positive")
        if cls.BOMB_BLAST_RANGE <= 0:
            errors.append("BOMB_BLAST_RANGE must be positive")
        if cls.BOMB_FUSE_MIN >= cls.BOMB_FUSE_MAX:
            errors.append("BOMB_FUSE_MIN must be less than BOMB_FUSE_MAX")
        if cls.PLAYER_MOVE_COOLDOWN <= 0:
            errors.append("PLAYER_MOVE_COOLDOWN must be positive")
        if cls.MAX_STAGES <= 0:
            errors.append("MAX_STAGES must be positive")
        if not (0 <= cls.BOX_CHANCE_BASE <= 1):
            errors.append("BOX_CHANCE_BASE must be between 0 and 1")
        if not (0 <= cls.CARD_DROP_CHANCE <= 1):
            errors.append("CARD_DROP_CHANCE must be between 0 and 1")
        if not (0 <= cls.SLOW_STRENGTH <= 1):
            errors.append("SLOW_STRENGTH must be between 0 and 1")
        
        if errors:
            for error in errors:
                print(f"Config Error: {error}")
            return False
        
        return True


# Global configuration instance
GAME_CONFIG = GameConfig()

# Validate configuration on import
if not GameConfig.validate_config():
    raise ValueError("Invalid game configuration detected!")
