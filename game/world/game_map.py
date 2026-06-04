"""
Game Map
Manages the game grid and level layout
"""

import random
import math
import pygame
from config.game_config import GameConfig
from config.colors import Colors
from game.world.tile import TileType



class GameMap:
    """Game map with grid-based layout"""
    
    def __init__(self, box_probability: float = 0.45):
        self.box_probability = max(0.15, min(0.62, box_probability))
        self.grid = [[TileType.EMPTY for _ in range(GameConfig.COLS)] 
                     for _ in range(GameConfig.ROWS)]
        self.door_locked = True
        self._build_level()
    
    def _build_level(self):
        """Build a balanced level with safe areas"""
        # Add borders
        for r in range(GameConfig.ROWS):
            for c in range(GameConfig.COLS):
                if r == 0 or r == GameConfig.ROWS - 1 or c == 0 or c == GameConfig.COLS - 1:
                    self.grid[r][c] = TileType.WALL
                elif r % 2 == 0 and c % 2 == 0:
                    self.grid[r][c] = TileType.WALL
        
        # Add boxes strategically
        p = self.box_probability
        for r in range(1, GameConfig.ROWS - 1):
            for c in range(1, GameConfig.COLS - 1):
                if self.grid[r][c] == TileType.WALL:
                    continue
                if random.random() < p:
                    self.grid[r][c] = TileType.BOX
        
        # Clear start areas
        self._clear_start_areas()
    
    def _clear_start_areas(self):
        """Secure start areas for player and enemy"""
        # Player area (top-left)
        for r, c in [(1, 1), (1, 2), (2, 1), (2, 2)]:
            if 0 <= r < GameConfig.ROWS and 0 <= c < GameConfig.COLS:
                self.grid[r][c] = TileType.EMPTY
        
        # Enemy area (bottom-right)
        for r, c in [(GameConfig.ROWS - 2, GameConfig.COLS - 2),
                     (GameConfig.ROWS - 2, GameConfig.COLS - 3),
                     (GameConfig.ROWS - 3, GameConfig.COLS - 2)]:
            if 0 <= r < GameConfig.ROWS and 0 <= c < GameConfig.COLS:
                self.grid[r][c] = TileType.EMPTY
    
    def is_solid(self, col: int, row: int) -> bool:
        """Check if position has solid object"""
        if not (0 <= row < GameConfig.ROWS and 0 <= col < GameConfig.COLS):
            return True
        return self.grid[row][col] in (TileType.WALL, TileType.BOX)
    
    def is_wall(self, col: int, row: int) -> bool:
        """Check if position is a wall"""
        if not (0 <= row < GameConfig.ROWS and 0 <= col < GameConfig.COLS):
            return True
        return self.grid[row][col] == TileType.WALL
    
    def destroy_box(self, col: int, row: int) -> bool:
        """Destroy a box and return if it was destroyed"""
        if self.grid[row][col] == TileType.BOX:
            self.grid[row][col] = TileType.EMPTY
            return True
        return False
    
    def _load_sprites(self):
        """Load and scale map tile sprites"""
        from utils.resource_loader import resource_loader
        tile_size = (GameConfig.TILE_SIZE, GameConfig.TILE_SIZE)
        
        self.floor_sprite = pygame.transform.scale(
            resource_loader.load_image("floor.png"), tile_size
        )
        self.wall_solid_sprite = pygame.transform.scale(
            resource_loader.load_image("wall_solid.png"), tile_size
        )
        self.wall_destructible_sprites = [
            pygame.transform.scale(resource_loader.load_image(f"wall_destructible_{i}.png"), tile_size)
            for i in range(3)
        ]
        self.door_locked_sprite = pygame.transform.scale(
            resource_loader.load_image("door_locked.png"), tile_size
        )
        self.door_unlocked_sprite = pygame.transform.scale(
            resource_loader.load_image("door_unlocked.png"), tile_size
        )
        self.sprites_loaded = True

    def draw(self, surface, offset_y: int = 0):
        """Draw game map with enhanced visuals"""
        if not getattr(self, 'sprites_loaded', False):
            self._load_sprites()
            
        for r in range(GameConfig.ROWS):
            for c in range(GameConfig.COLS):
                x = c * GameConfig.TILE_SIZE
                y = offset_y + r * GameConfig.TILE_SIZE
                
                tile = self.grid[r][c]
                
                if tile == TileType.WALL:
                    surface.blit(self.wall_solid_sprite, (x, y))
                elif tile == TileType.BOX:
                    var_idx = (r * 7 + c * 13) % 3
                    surface.blit(self.wall_destructible_sprites[var_idx], (x, y))
                elif tile == TileType.DOOR:
                    if getattr(self, 'door_locked', True):
                        surface.blit(self.door_locked_sprite, (x, y))
                    else:
                        surface.blit(self.door_unlocked_sprite, (x, y))
                else:
                    surface.blit(self.floor_sprite, (x, y))
    
    def _draw_wall(self, surface, rect):
        """Draw wall with gradient and 3D effect"""
        # Main wall with gradient effect
        pygame.draw.rect(surface, Colors.WALL_MAIN, rect)
        
        # Add gradient highlight on top-left
        highlight_rect = pygame.Rect(rect.x + 2, rect.y + 2, 
                                  rect.width - 4, rect.height // 3)
        pygame.draw.rect(surface, Colors.WALL_HIGHLIGHT, highlight_rect)
        
        # Add shadow on bottom-right
        shadow_rect = pygame.Rect(rect.x + rect.width // 2, 
                               rect.y + rect.height // 2,
                               rect.width // 2 - 2, rect.height // 2 - 2)
        pygame.draw.rect(surface, Colors.WALL_SHADOW, shadow_rect)
        
        # Draw border
        pygame.draw.rect(surface, Colors.WALL_BORDER, rect, 2)
        
        # Add inner border for depth
        inner_rect = pygame.Rect(rect.x + 2, rect.y + 2, 
                               rect.width - 4, rect.height - 4)
        pygame.draw.rect(surface, Colors.WALL_SHADOW, inner_rect, 1)
    
    def _draw_box(self, surface, rect):
        """Draw box with wooden texture and 3D effect"""
        # Main box color
        pygame.draw.rect(surface, Colors.BOX_MAIN, rect)
        
        # Add wooden texture with horizontal lines
        for i in range(2, rect.height - 2, 4):
            pygame.draw.line(surface, Colors.BOX_SHADOW, 
                         (rect.x + 2, rect.y + i),
                         (rect.x + rect.width - 2, rect.y + i), 1)
        
        # Add highlight on top-left
        highlight_rect = pygame.Rect(rect.x + 3, rect.y + 3, 
                                  rect.width - 6, rect.height // 3)
        pygame.draw.rect(surface, Colors.BOX_HIGHLIGHT, highlight_rect)
        
        # Add shadow on bottom-right
        shadow_rect = pygame.Rect(rect.x + rect.width // 2, 
                               rect.y + rect.height // 2,
                               rect.width // 2 - 3, rect.height // 2 - 3)
        pygame.draw.rect(surface, Colors.BOX_SHADOW, shadow_rect)
        
        # Draw border
        pygame.draw.rect(surface, Colors.BOX_BORDER, rect, 2)
        
        # Add inner border for depth
        inner_rect = pygame.Rect(rect.x + 2, rect.y + 2, 
                               rect.width - 4, rect.height - 4)
        pygame.draw.rect(surface, Colors.BOX_SHADOW, inner_rect, 1)
    
    def _draw_floor(self, surface, rect):
        """Draw floor with subtle gradient pattern"""
        # Main floor color
        pygame.draw.rect(surface, Colors.FLOOR_MAIN, rect)
        
        # Add subtle checkerboard pattern for depth
        checker_size = 4
        for i in range(0, rect.width, checker_size * 2):
            for j in range(0, rect.height, checker_size * 2):
                checker_rect = pygame.Rect(rect.x + i, rect.y + j, 
                                      checker_size, checker_size)
                pygame.draw.rect(surface, Colors.FLOOR_HIGHLIGHT, checker_rect)
                
                checker_rect2 = pygame.Rect(rect.x + i + checker_size, 
                                        rect.y + j + checker_size, 
                                        checker_size, checker_size)
                pygame.draw.rect(surface, Colors.FLOOR_HIGHLIGHT, checker_rect2)
        
        # Draw subtle border
        pygame.draw.rect(surface, Colors.FLOOR_BORDER, rect, 1)

    def _draw_door(self, surface, rect):
        """Draw exit door with lock or glowing portal"""
        # First draw floor underneath
        self._draw_floor(surface, rect)
        
        # Draw stone archway
        # Left pillar
        pygame.draw.rect(surface, (80, 90, 100), (rect.x + 2, rect.y + 8, 6, rect.height - 8))
        pygame.draw.rect(surface, (50, 55, 60), (rect.x + 2, rect.y + 8, 6, rect.height - 8), 1)
        # Right pillar
        pygame.draw.rect(surface, (80, 90, 100), (rect.x + rect.width - 8, rect.y + 8, 6, rect.height - 8))
        pygame.draw.rect(surface, (50, 55, 60), (rect.x + rect.width - 8, rect.y + 8, 6, rect.height - 8), 1)
        # Arch top
        pygame.draw.rect(surface, (90, 100, 110), (rect.x + 2, rect.y + 2, rect.width - 4, 8), border_radius=3)
        pygame.draw.rect(surface, (50, 55, 60), (rect.x + 2, rect.y + 2, rect.width - 4, 8), 1, border_radius=3)
        
        # Inner portal area
        inner_rect = pygame.Rect(rect.x + 8, rect.y + 10, rect.width - 16, rect.height - 10)
        
        if getattr(self, 'door_locked', True):
            # Locked door: draw solid wood planks
            pygame.draw.rect(surface, (120, 70, 30), inner_rect)
            # Plank lines
            pygame.draw.line(surface, (70, 40, 15), (rect.x + 14, rect.y + 10), (rect.x + 14, rect.y + rect.height), 1)
            pygame.draw.line(surface, (70, 40, 15), (rect.x + 20, rect.y + 10), (rect.x + 20, rect.y + rect.height), 1)
            pygame.draw.line(surface, (70, 40, 15), (rect.x + 26, rect.y + 10), (rect.x + 26, rect.y + rect.height), 1)
            pygame.draw.rect(surface, (60, 35, 15), inner_rect, 1)
            
            # Big golden lock icon in the middle
            cx = rect.x + rect.width // 2
            cy = rect.y + rect.height // 2 + 3
            # Lock loop
            pygame.draw.arc(surface, (200, 170, 50), (cx - 5, cy - 6, 10, 10), 0, math.pi, 2)
            # Lock body
            pygame.draw.rect(surface, (230, 190, 40), (cx - 6, cy - 1, 12, 9), border_radius=2)
            pygame.draw.rect(surface, (160, 130, 20), (cx - 6, cy - 1, 12, 9), 1, border_radius=2)
            # Keyhole
            pygame.draw.circle(surface, (30, 20, 10), (cx, cy + 2), 2)
            pygame.draw.line(surface, (30, 20, 10), (cx, cy + 2), (cx, cy + 6), 2)
        else:
            # Unlocked portal: swirling purple/blue glow
            pulse = (math.sin(pygame.time.get_ticks() * 0.01) + 1.0) * 0.5 # 0.0 to 1.0
            portal_color = (138, 43, 226) # Purple
            
            pygame.draw.rect(surface, (10, 10, 20), inner_rect)
            
            # Concentric glowing rings
            cx = rect.x + rect.width // 2
            cy = rect.y + rect.height // 2 + 5
            max_r = 12
            for i in range(3, 0, -1):
                r = int(max_r * (i / 3.0) + pulse * 2)
                alpha_color = Colors.adjust_brightness(portal_color, 0.5 + i * 0.25)
                pygame.draw.circle(surface, alpha_color, (cx, cy), r, 1)
            
            # Center bright white core
            pygame.draw.circle(surface, (255, 255, 255), (cx, cy), 3 + int(pulse * 2))
