"""
Enemy Entity
Manages enemy AI and behavior
"""

import math
import random
import pygame
from typing import Set, Tuple
from config.game_config import GameConfig
from config.colors import Colors


class Enemy:
    """Enemy character with AI behavior"""
    
    def __init__(self, col: int, row: int, enemy_type: str = "normal"):
        self.grid_col = col
        self.grid_row = row
        self.x = col * GameConfig.TILE_SIZE
        self.y = row * GameConfig.TILE_SIZE
        self.alive = True
        self.think_timer = 0
        self.enemy_type = enemy_type
        self.animation_offset = 0.0
        self.angry_phase = 0.0
        self.slowed = False
        self.slowed_timer = 0
    
    def update(self, game_map, bombs_positions: Set[Tuple[int, int]], 
               dt_ms: float, time_scale: float, player_col: int, player_row: int,
               think_range: Tuple[float, float], global_slow: bool = False):
        """Update enemy AI"""
        if not self.alive:
            return
        
        # Update animations
        self.animation_offset += dt_ms * 0.008
        self.angry_phase += dt_ms * 0.008
        
        # Smooth interpolation to target grid position
        target_x = self.grid_col * GameConfig.TILE_SIZE
        target_y = self.grid_row * GameConfig.TILE_SIZE
        dt_sec = dt_ms / 1000.0
        
        # Snap if distance is too large
        if abs(self.x - target_x) > GameConfig.TILE_SIZE * 1.5 or abs(self.y - target_y) > GameConfig.TILE_SIZE * 1.5:
            self.x = target_x
            self.y = target_y
        else:
            # Lerp screen coordinates
            lerp_speed = 10.0  # Adjust for smooth speed
            if self.slowed or global_slow:
                lerp_speed = 4.0
            self.x += (target_x - self.x) * min(1.0, dt_sec * lerp_speed)
            self.y += (target_y - self.y) * min(1.0, dt_sec * lerp_speed)
        
        # Apply slow effect
        if self.slowed:
            self.slowed_timer -= dt_ms
            if self.slowed_timer <= 0:
                self.slowed = False
        
        speed_mult = 0.4 if (self.slowed or global_slow) else 1.0
        
        self.think_timer -= dt_ms * time_scale * speed_mult
        if self.think_timer > 0:
            return
        
        # Move based on enemy type
        if self.enemy_type == "aggressive":
            self._move_aggressive(game_map, bombs_positions, player_col, player_row)
        else:
            self._move_random(game_map, bombs_positions)
        
        # Set next think time
        think_time = think_range[0] if (self.slowed or global_slow) else think_range[1]
        self.think_timer = random.uniform(think_time * 0.5, think_time)
    
    def _move_random(self, game_map, bombs_positions: Set[Tuple[int, int]]):
        """Random movement"""
        directions = [(1, 0), (-1, 0), (0, 1), (0, -1)]
        random.shuffle(directions)
        
        for dc, dr in directions:
            nc, nr = self.grid_col + dc, self.grid_row + dr
            if not game_map.is_solid(nc, nr) and (nc, nr) not in bombs_positions:
                self.grid_col, self.grid_row = nc, nr
                return
    
    def _move_aggressive(self, game_map, bombs_positions: Set[Tuple[int, int]],
                         player_col: int, player_row: int):
        """Aggressive movement towards player"""
        dc = 0 if player_col == self.grid_col else (1 if player_col > self.grid_col else -1)
        dr = 0 if player_row == self.grid_row else (1 if player_row > self.grid_row else -1)
        candidates = []
        
        # Try to move towards player
        if dc != 0:
            nc, nr = self.grid_col + dc, self.grid_row
            if not game_map.is_solid(nc, nr) and (nc, nr) not in bombs_positions:
                candidates.append((dc, 0))
        
        if dr != 0:
            nc, nr = self.grid_col, self.grid_row + dr
            if not game_map.is_solid(nc, nr) and (nc, nr) not in bombs_positions:
                candidates.append((0, dr))
        
        if candidates:
            dc, dr = random.choice(candidates)
            self.grid_col += dc
            self.grid_row += dr
        else:
            self._move_random(game_map, bombs_positions)
    
    def apply_slow(self):
        """Apply slow effect to enemy"""
        self.slowed = True
        self.slowed_timer = GameConfig.SLOW_ENEMY_DURATION
    
    def _load_sprites(self):
        """Load and split enemy sprites from sheet"""
        from utils.resource_loader import resource_loader
        tile_size = (GameConfig.TILE_SIZE, GameConfig.TILE_SIZE)
        
        normal_raw = resource_loader.load_image("enemy_normal_sheet.png")
        aggressive_raw = resource_loader.load_image("enemy_aggressive_sheet.png")
        
        self.normal_sprites = []
        self.aggressive_sprites = []
        for f in range(4):
            rect = pygame.Rect(f * 64, 0, 64, 64)
            self.normal_sprites.append(pygame.transform.scale(normal_raw.subsurface(rect), tile_size))
            self.aggressive_sprites.append(pygame.transform.scale(aggressive_raw.subsurface(rect), tile_size))
            
        # Create soft shadow surface
        self.shadow_surf = pygame.Surface((34, 10), pygame.SRCALPHA)
        pygame.draw.ellipse(self.shadow_surf, (0, 0, 0, 70), self.shadow_surf.get_rect())
        
        self.sprites_loaded = True

    def draw(self, surface, offset_y: int = 0):
        """Draw the enemy with enhanced visuals"""
        if not self.alive:
            return
            
        if not getattr(self, 'sprites_loaded', False):
            self._load_sprites()
        
        cx = int(self.x) + GameConfig.TILE_SIZE // 2
        cy = offset_y + int(self.y) + GameConfig.TILE_SIZE // 2
        
        # Draw soft shadow centered at the bottom of the grid cell
        shadow_w, shadow_h = self.shadow_surf.get_size()
        shadow_x = cx - shadow_w // 2
        shadow_y = offset_y + int(self.y) + GameConfig.TILE_SIZE - shadow_h + 2
        surface.blit(self.shadow_surf, (shadow_x, shadow_y))
        
        # Determine animated sprite frame
        frame_idx = int(self.animation_offset) % 4
        if self.enemy_type == "aggressive":
            sprite = self.aggressive_sprites[frame_idx]
        else:
            sprite = self.normal_sprites[frame_idx]
            
        # Draw base sprite
        surface.blit(sprite, (self.x, offset_y + self.y))
        
        # Apply slow ice effect ring overlay on top of the sprite
        if self.slowed:
            main_color = Colors.ENEMY_SLOWED
            crystal_radius = GameConfig.TILE_SIZE // 3 + 4
            for i in range(3, 0, -1):
                pygame.draw.circle(surface, Colors.adjust_brightness(main_color, 1.2 + i * 0.1),
                                 (cx, cy), crystal_radius - i, 1)
