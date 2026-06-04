"""
Player Entity
Manages player movement, abilities, and state
"""

import math
import pygame
from typing import Tuple, Set
from config.game_config import GameConfig
from config.colors import Colors
from game.entities.card import CardType


class Player:
    """Player character with abilities and power-ups"""
    
    def __init__(self, col: int, row: int):
        self.grid_col = col
        self.grid_row = row
        self.x = col * GameConfig.TILE_SIZE
        self.y = row * GameConfig.TILE_SIZE
        self.alive = True
        self.lives = 1  # Number of lives
        self.move_cooldown = 0
        self.score = 0
        self.animation_offset = 0.0
        self.direction = 0  # 0: down, 1: right, 2: up, 3: left
        self.walk_cycle = 0.0
        
        # Power-up abilities
        self.active_powers = {
            'shield': False,
            'shield_timer': 0,
            'speed_boost': False,
            'speed_boost_timer': 0,
            'double_score': False,
            'double_score_timer': 0
        }
        
        # Permanent upgrades
        self.bomb_power = 1  # Explosion power
        self.max_bombs = 1   # Maximum bombs
        self.placed_bombs = 0  # Currently placed bombs
        self.move_speed = GameConfig.PLAYER_MOVE_COOLDOWN
    
    def get_center(self, offset_y: int = 0) -> Tuple[int, int]:
        """Get player center position"""
        cx = int(self.x) + GameConfig.TILE_SIZE // 2
        cy = offset_y + int(self.y) + GameConfig.TILE_SIZE // 2
        return cx, cy
    
    def try_move(self, dcol: int, drow: int, game_map, 
                 bombs_positions: Set[Tuple[int, int]], time_scale: float = 1.0,
                 pass_solids: bool = False) -> bool:
        """Try to move player"""
        if not self.alive:
            return False
        
        # Apply variable speed
        current_speed = self.move_speed
        if self.active_powers['speed_boost']:
            current_speed = int(current_speed * 0.6)
        
        self.move_cooldown -= int(16 * time_scale)
        if self.move_cooldown > 0:
            return False
        
        nc, nr = self.grid_col + dcol, self.grid_row + drow

        if not (0 <= nr < GameConfig.ROWS and 0 <= nc < GameConfig.COLS):
            return False
        if not pass_solids and game_map.is_solid(nc, nr):
            return False
        if (nc, nr) in bombs_positions:
            return False
        
        self.grid_col, self.grid_row = nc, nr
        self.move_cooldown = current_speed
        self.animation_offset = 5
        self.walk_cycle += 0.5
        
        # Update direction
        if dcol > 0:
            self.direction = 1
        elif dcol < 0:
            self.direction = 3
        elif drow > 0:
            self.direction = 0
        elif drow < 0:
            self.direction = 2
        
        return True
    
    def update_animation(self, dt: float):
        """Update player animations"""
        if self.animation_offset > 0:
            self.animation_offset -= dt * 10
        else:
            self.animation_offset = 0
        self.walk_cycle += dt * 8
        
        # Smooth interpolation to target grid position
        target_x = self.grid_col * GameConfig.TILE_SIZE
        target_y = self.grid_row * GameConfig.TILE_SIZE
        
        # Snap if distance is too large (e.g. respawn or level change)
        if abs(self.x - target_x) > GameConfig.TILE_SIZE * 1.5 or abs(self.y - target_y) > GameConfig.TILE_SIZE * 1.5:
            self.x = target_x
            self.y = target_y
        else:
            # Constant speed movement for precise control feel
            cooldown_sec = (GameConfig.PLAYER_MOVE_COOLDOWN * 0.6 if self.active_powers['speed_boost'] else GameConfig.PLAYER_MOVE_COOLDOWN) / 1000.0
            speed = GameConfig.TILE_SIZE / cooldown_sec
            
            # Move x
            if self.x < target_x:
                self.x = min(target_x, self.x + speed * dt)
            elif self.x > target_x:
                self.x = max(target_x, self.x - speed * dt)
                
            # Move y
            if self.y < target_y:
                self.y = min(target_y, self.y + speed * dt)
            elif self.y > target_y:
                self.y = max(target_y, self.y - speed * dt)
        
        # Update power timers
        if self.active_powers['shield']:
            self.active_powers['shield_timer'] -= dt * 1000
            if self.active_powers['shield_timer'] <= 0:
                self.active_powers['shield'] = False
        
        if self.active_powers['speed_boost']:
            self.active_powers['speed_boost_timer'] -= dt * 1000
            if self.active_powers['speed_boost_timer'] <= 0:
                self.active_powers['speed_boost'] = False
        
        if self.active_powers['double_score']:
            self.active_powers['double_score_timer'] -= dt * 1000
            if self.active_powers['double_score_timer'] <= 0:
                self.active_powers['double_score'] = False
    
    def can_place_bomb(self) -> bool:
        """Check if player can place a bomb"""
        return self.placed_bombs < self.max_bombs
    
    def add_bomb(self):
        """Add a bomb to placed count"""
        self.placed_bombs += 1
    
    def remove_bomb(self):
        """Remove a bomb from placed count"""
        self.placed_bombs = max(0, self.placed_bombs - 1)
    
    def take_damage(self) -> bool:
        """Apply damage to player, returns True if player died"""
        if self.active_powers['shield']:
            self.active_powers['shield'] = False
            return False  # Player was protected
        
        if self.lives > 1:
            self.lives -= 1
            return False  # Lost a life but didn't die
        else:
            self.alive = False
            return True  # Player died
    
    def collect_card(self, card_type: CardType):
        """Apply card effect"""
        if card_type == CardType.SHIELD:
            self.active_powers['shield'] = True
            self.active_powers['shield_timer'] = GameConfig.SHIELD_DURATION
            
        elif card_type == CardType.BOMB_POWER:
            self.bomb_power += 1
            if self.bomb_power > GameConfig.MAX_BOMB_POWER:
                self.bomb_power = GameConfig.MAX_BOMB_POWER
                
        elif card_type == CardType.EXTRA_BOMB:
            self.max_bombs += 1
            if self.max_bombs > GameConfig.MAX_BOMBS:
                self.max_bombs = GameConfig.MAX_BOMBS
                
        elif card_type == CardType.SPEED:
            self.active_powers['speed_boost'] = True
            self.active_powers['speed_boost_timer'] = GameConfig.SPEED_BOOST_DURATION
            
        elif card_type == CardType.HEART:
            self.lives += 1
            if self.lives > GameConfig.MAX_LIVES:
                self.lives = GameConfig.MAX_LIVES
                
        elif card_type == CardType.DOUBLE_SCORE:
            self.active_powers['double_score'] = True
            self.active_powers['double_score_timer'] = GameConfig.DOUBLE_SCORE_DURATION
    
    def _load_sprites(self):
        """Load and split player walk sprite sheet"""
        from utils.resource_loader import resource_loader
        self.large_size = int(GameConfig.TILE_SIZE * 1.15)
        tile_size = (self.large_size, self.large_size)
        raw_sheet = resource_loader.load_image("player_walk_sheet.png")
        self.sprites = {}
        for d in range(4): # 0: down, 1: right, 2: up, 3: left
            self.sprites[d] = []
            for f in range(4):
                rect = pygame.Rect(f * 64, d * 64, 64, 64)
                frame_surf = raw_sheet.subsurface(rect)
                scaled_frame = pygame.transform.scale(frame_surf, tile_size)
                self.sprites[d].append(scaled_frame)
                
        # Create soft shadow surface
        self.shadow_surf = pygame.Surface((38, 12), pygame.SRCALPHA)
        pygame.draw.ellipse(self.shadow_surf, (0, 0, 0, 70), self.shadow_surf.get_rect())
        
        self.sprites_loaded = True

    def draw(self, surface, offset_y: int = 0):
        """Draw the player with enhanced visuals"""
        if not self.alive:
            return
            
        if not getattr(self, 'sprites_loaded', False):
            self._load_sprites()
            
        cx, cy = self.get_center(offset_y)
        
        # Draw soft shadow centered at the bottom of the grid cell
        shadow_w, shadow_h = self.shadow_surf.get_size()
        shadow_x = cx - shadow_w // 2
        shadow_y = offset_y + int(self.y) + GameConfig.TILE_SIZE - shadow_h + 2
        surface.blit(self.shadow_surf, (shadow_x, shadow_y))
        
        # Calculate visual coordinates for the 15% enlarged player sprite
        draw_x = int(self.x) - (self.large_size - GameConfig.TILE_SIZE) // 2
        draw_y = offset_y + int(self.y) - (self.large_size - GameConfig.TILE_SIZE) - self.animation_offset
        visual_cy = draw_y + self.large_size // 2
        
        # Draw enhanced shield effect with gradient around player's visual center
        if self.active_powers['shield']:
            shield_alpha = (math.sin(pygame.time.get_ticks() * 0.008) + 1) / 2
            shield_radius = self.large_size // 2 + 2
            
            # Outer shield glow
            for i in range(3, 0, -1):
                alpha = int(50 * shield_alpha * (i / 3))
                pygame.draw.circle(surface, Colors.SHIELD, 
                                 (cx, visual_cy), shield_radius + i, 1)
            
            # Main shield
            pygame.draw.circle(surface, Colors.SHIELD, 
                             (cx, visual_cy), shield_radius, 2)
                             
        # Determine walking frame (frame 0 is idle standing frame)
        target_x = self.grid_col * GameConfig.TILE_SIZE
        target_y = self.grid_row * GameConfig.TILE_SIZE
        is_moving = abs(self.x - target_x) > 1 or abs(self.y - target_y) > 1
        frame_idx = int(self.walk_cycle) % 4 if is_moving else 0
        
        # Draw player sprite
        sprite = self.sprites[self.direction][frame_idx]
        surface.blit(sprite, (draw_x, draw_y))
