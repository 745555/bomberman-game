"""
Bomb Entity
Manages bomb placement and explosion
"""

import math
import pygame
from config.game_config import GameConfig
from config.colors import Colors


class Bomb:
    """Bomb with fuse and explosion"""
    
    def __init__(self, col: int, row: int, fuse_ms: float, power: int = 1):
        self.grid_col = col
        self.grid_row = row
        self.fuse_remaining = fuse_ms
        self.initial_fuse = fuse_ms
        self.pulse_phase = 0.0
        self.power = power
    
    def update(self, dt_ms: float, time_scale: float) -> bool:
        """Update bomb fuse"""
        self.fuse_remaining -= dt_ms * time_scale
        self.pulse_phase += dt_ms * 0.01
        return self.fuse_remaining <= 0
    
    def get_pulse_size(self) -> float:
        """Get pulse size for visual effect"""
        progress = 1.0 - (self.fuse_remaining / self.initial_fuse)
        return 1.0 + math.sin(self.pulse_phase) * 0.2 * progress
    
    def _load_sprites(self):
        from utils.resource_loader import resource_loader
        self.bomb_sprite = resource_loader.load_image("bomb.png")
        # Create soft shadow surface (slightly smaller for the bomb)
        self.shadow_surf = pygame.Surface((30, 9), pygame.SRCALPHA)
        pygame.draw.ellipse(self.shadow_surf, (0, 0, 0, 70), self.shadow_surf.get_rect())
        self.sprites_loaded = True

    def draw(self, surface, offset_y: int = 0):
        """Draw the bomb"""
        if not getattr(self, 'sprites_loaded', False):
            self._load_sprites()
            
        cx = self.grid_col * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2
        cy = offset_y + self.grid_row * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE // 2
        
        # Draw soft shadow centered at the bottom of the grid cell
        shadow_w, shadow_h = self.shadow_surf.get_size()
        shadow_x = cx - shadow_w // 2
        shadow_y = offset_y + self.grid_row * GameConfig.TILE_SIZE + GameConfig.TILE_SIZE - shadow_h + 2
        surface.blit(self.shadow_surf, (shadow_x, shadow_y))
        
        # Pulse effect
        pulse = self.get_pulse_size()
        size = int(GameConfig.TILE_SIZE * pulse)
        
        # Scale bomb sprite dynamically for pulse animation
        scaled_bomb = pygame.transform.scale(self.bomb_sprite, (size, size))
        
        # Blit in the center of the cell
        x = cx - size // 2
        y = cy - size // 2
        surface.blit(scaled_bomb, (x, y))
        
        # Warning flash when fuse is low
        fuse_progress = self.fuse_remaining / self.initial_fuse
        if fuse_progress < 0.3:
            pygame.draw.circle(surface, (255, 0, 0), (cx, cy), size // 2, 2)
