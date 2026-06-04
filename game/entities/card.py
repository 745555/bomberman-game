"""
Card Entity
Power-up cards that players can collect
"""

import math
import pygame
from enum import Enum
from config.game_config import GameConfig
from config.colors import Colors


class CardType(Enum):
    """Types of power-up cards"""
    SHIELD = "shield"
    BOMB_POWER = "bomb_power"
    EXTRA_BOMB = "extra_bomb"
    SPEED = "speed"
    HEART = "heart"
    DOUBLE_SCORE = "double_score"
    SLOW_ENEMY = "slow_enemy"


class Card:
    """Power-up card with visual effects"""
    
    def __init__(self, col: int, row: int, card_type: CardType):
        self.grid_col = col
        self.grid_row = row
        self.card_type = card_type
        self.life = True
        self.animation_phase = 0.0
        
    def update(self, dt_ms: float):
        """Update card animation"""
        self.animation_phase += dt_ms * 0.008
        
    def _load_sprites(self):
        from utils.resource_loader import resource_loader
        self.sprites = {}
        tile_size = (GameConfig.TILE_SIZE, GameConfig.TILE_SIZE)
        for card_type in CardType:
            filename = f"card_{card_type.value}.png"
            img = resource_loader.load_image(filename)
            self.sprites[card_type] = pygame.transform.scale(img, tile_size)
        self.sprites_loaded = True

    def draw(self, surface, offset_y: int = 0):
        """Draw the card with premium trading card look and realistic vector icons"""
        if not getattr(self, 'sprites_loaded', False):
            self._load_sprites()
            
        cx = self.grid_col * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2
        cy = offset_y + self.grid_row * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2
        
        # Bounce effect (floating card animation)
        bounce = math.sin(self.animation_phase) * 4
        y_pos = cy + bounce
        
        # Get card sprite
        sprite = self.sprites[self.card_type]
        
        # Blit centered in the grid tile
        x = cx - GameConfig.TILE_SIZE // 2
        y = y_pos - GameConfig.TILE_SIZE // 2
        surface.blit(sprite, (x, y))

    def _get_icon_text(self) -> str:
        """Get icon text for card type (used for test compatibility)"""
        icons = {
            CardType.SHIELD: "S",
            CardType.BOMB_POWER: "B",
            CardType.EXTRA_BOMB: "2",
            CardType.SPEED: "F",
            CardType.HEART: "H",
            CardType.DOUBLE_SCORE: "2",
            CardType.SLOW_ENEMY: "Z"
        }
        return icons.get(self.card_type, "?")
