"""
Level Generator
Generates procedural levels for the game
"""

import random
from typing import List, Tuple
from config.game_config import GameConfig
from game.world.tile import TileType


class LevelGenerator:
    """Generates procedural game levels"""
    
    def __init__(self):
        self.patterns = {
            'classic': self._generate_classic,
            'symmetric': self._generate_symmetric,
            'maze': self._generate_maze,
            'open': self._generate_open,
            'spiral': self._generate_spiral,
            'diamond': self._generate_diamond,
            'garden': self._generate_garden
        }
    
    def generate_level(self, stage: int, pattern: str = 'classic') -> List[List[TileType]]:
        """Generate a level for the given stage"""
        generator = self.patterns.get(pattern, self._generate_classic)
        return generator(stage)
    
    def _generate_classic(self, stage: int) -> List[List[TileType]]:
        """Generate classic bomberman level"""
        grid = [[TileType.EMPTY for _ in range(GameConfig.COLS)] 
                for _ in range(GameConfig.ROWS)]
        
        # Add borders
        self._add_borders(grid)
        
        # Add pillar walls
        for r in range(2, GameConfig.ROWS - 2, 2):
            for c in range(2, GameConfig.COLS - 2, 2):
                grid[r][c] = TileType.WALL
        
        # Add boxes with increasing density
        box_probability = GameConfig.get_box_probability_for_stage(stage)
        for r in range(1, GameConfig.ROWS - 1):
            for c in range(1, GameConfig.COLS - 1):
                if grid[r][c] == TileType.EMPTY and random.random() < box_probability:
                    grid[r][c] = TileType.BOX
        
        # Clear start areas
        self._clear_start_areas(grid)
        
        return grid
    
    def _generate_symmetric(self, stage: int) -> List[List[TileType]]:
        """Generate symmetric level"""
        grid = [[TileType.EMPTY for _ in range(GameConfig.COLS)] 
                for _ in range(GameConfig.ROWS)]
        
        # Add borders
        self._add_borders(grid)
        
        # Generate half and mirror
        half_cols = GameConfig.COLS // 2
        for r in range(1, GameConfig.ROWS - 1):
            for c in range(1, half_cols):
                if r % 2 == 0 and c % 2 == 0:
                    grid[r][c] = TileType.WALL
                    grid[r][GameConfig.COLS - 1 - c] = TileType.WALL
                elif random.random() < 0.4:
                    grid[r][c] = TileType.BOX
                    grid[r][GameConfig.COLS - 1 - c] = TileType.BOX
        
        # Clear start areas
        self._clear_start_areas(grid)
        
        return grid
    
    def _generate_maze(self, stage: int) -> List[List[TileType]]:
        """Generate maze-like level"""
        grid = [[TileType.EMPTY for _ in range(GameConfig.COLS)] 
                for _ in range(GameConfig.ROWS)]
        
        # Add borders
        self._add_borders(grid)
        
        # Create maze paths
        for r in range(2, GameConfig.ROWS - 2, 2):
            for c in range(2, GameConfig.COLS - 2, 2):
                grid[r][c] = TileType.WALL
                
                # Randomly extend walls
                if random.random() < 0.7:
                    if random.random() < 0.5 and r < GameConfig.ROWS - 3:
                        grid[r + 1][c] = TileType.WALL
                    elif c < GameConfig.COLS - 3:
                        grid[r][c + 1] = TileType.WALL
        
        # Add some boxes
        for r in range(1, GameConfig.ROWS - 1):
            for c in range(1, GameConfig.COLS - 1):
                if grid[r][c] == TileType.EMPTY and random.random() < 0.2:
                    grid[r][c] = TileType.BOX
        
        # Clear start areas
        self._clear_start_areas(grid)
        
        return grid
    
    def _generate_open(self, stage: int) -> List[List[TileType]]:
        """Generate open level with fewer obstacles"""
        grid = [[TileType.EMPTY for _ in range(GameConfig.COLS)] 
                for _ in range(GameConfig.ROWS)]
        
        # Add borders
        self._add_borders(grid)
        
        # Add scattered walls
        wall_count = min(10 + stage * 2, 20)
        for _ in range(wall_count):
            r = random.randint(2, GameConfig.ROWS - 3)
            c = random.randint(2, GameConfig.COLS - 3)
            if not self._is_near_start(r, c):
                grid[r][c] = TileType.WALL
        
        # Add fewer boxes
        for r in range(1, GameConfig.ROWS - 1):
            for c in range(1, GameConfig.COLS - 1):
                if grid[r][c] == TileType.EMPTY and random.random() < 0.2:
                    grid[r][c] = TileType.BOX
        
        # Clear start areas
        self._clear_start_areas(grid)
        
        return grid
    
    def _add_borders(self, grid: List[List[TileType]]):
        """Add border walls to grid"""
        for r in range(GameConfig.ROWS):
            for c in range(GameConfig.COLS):
                if r == 0 or r == GameConfig.ROWS - 1 or c == 0 or c == GameConfig.COLS - 1:
                    grid[r][c] = TileType.WALL
    
    def _clear_start_areas(self, grid: List[List[TileType]]):
        """Clear start areas for player and enemy"""
        # Player area (top-left)
        for r, c in [(1, 1), (1, 2), (2, 1), (2, 2)]:
            if 0 <= r < GameConfig.ROWS and 0 <= c < GameConfig.COLS:
                grid[r][c] = TileType.EMPTY
        
        # Enemy area (bottom-right)
        for r, c in [(GameConfig.ROWS - 2, GameConfig.COLS - 2),
                     (GameConfig.ROWS - 2, GameConfig.COLS - 3),
                     (GameConfig.ROWS - 3, GameConfig.COLS - 2)]:
            if 0 <= r < GameConfig.ROWS and 0 <= c < GameConfig.COLS:
                grid[r][c] = TileType.EMPTY
    
    def _is_near_start(self, r: int, c: int) -> bool:
        """Check if position is near start areas"""
        # Near player start
        if abs(r - 1) <= 2 and abs(c - 1) <= 2:
            return True
        # Near enemy start
        if abs(r - (GameConfig.ROWS - 2)) <= 2 and abs(c - (GameConfig.COLS - 2)) <= 2:
            return True
        return False
    
    def _generate_spiral(self, stage: int) -> List[List[TileType]]:
        """Generate beautiful spiral pattern"""
        grid = [[TileType.EMPTY for _ in range(GameConfig.COLS)] 
                for _ in range(GameConfig.ROWS)]
        
        # Add borders
        self._add_borders(grid)
        
        # Create spiral walls from outside in
        center_r, center_c = GameConfig.ROWS // 2, GameConfig.COLS // 2
        directions = [(0, 1), (1, 0), (0, -1), (-1, 0)]  # right, down, left, up
        
        r, c = 1, 1
        dir_idx = 0
        steps = 1
        step_count = 0
        direction_changes = 0
        
        while r < GameConfig.ROWS - 1 and c < GameConfig.COLS - 1:
            if not self._is_near_start(r, c):
                grid[r][c] = TileType.WALL
            
            r += directions[dir_idx][0]
            c += directions[dir_idx][1]
            step_count += 1
            
            if step_count >= steps:
                step_count = 0
                dir_idx = (dir_idx + 1) % 4
                direction_changes += 1
                if direction_changes % 2 == 0:
                    steps += 1
        
        # Add boxes
        self._add_boxes_randomly(grid, stage)
        self._clear_start_areas(grid)
        return grid
    
    def _generate_diamond(self, stage: int) -> List[List[TileType]]:
        """Generate beautiful diamond pattern"""
        grid = [[TileType.EMPTY for _ in range(GameConfig.COLS)] 
                for _ in range(GameConfig.ROWS)]
        
        # Add borders
        self._add_borders(grid)
        
        # Create diamond walls
        center_r, center_c = GameConfig.ROWS // 2, GameConfig.COLS // 2
        
        for size in range(2, min(GameConfig.ROWS, GameConfig.COLS) // 2, 3):
            # Diamond shape walls
            for dr in range(-size, size + 1):
                for dc in range(-size, size + 1):
                    r, c = center_r + dr, center_c + dc
                    if (0 < r < GameConfig.ROWS - 1 and 0 < c < GameConfig.COLS - 1 and
                        abs(dr) + abs(dc) == size and not self._is_near_start(r, c)):
                        grid[r][c] = TileType.WALL
        
        # Add some random walls for complexity
        for _ in range(GameConfig.COLS // 4):
            r = random.randint(2, GameConfig.ROWS - 3)
            c = random.randint(2, GameConfig.COLS - 3)
            if grid[r][c] == TileType.EMPTY and not self._is_near_start(r, c):
                grid[r][c] = TileType.WALL
        
        # Add boxes
        self._add_boxes_randomly(grid, stage)
        self._clear_start_areas(grid)
        return grid
    
    def _generate_garden(self, stage: int) -> List[List[TileType]]:
        """Generate beautiful garden pattern with pathways"""
        grid = [[TileType.EMPTY for _ in range(GameConfig.COLS)] 
                for _ in range(GameConfig.ROWS)]
        
        # Add borders
        self._add_borders(grid)
        
        # Create garden pathways (horizontal and vertical)
        # Horizontal pathways
        for r in range(3, GameConfig.ROWS - 3, 4):
            for c in range(1, GameConfig.COLS - 1):
                if not self._is_near_start(r, c):
                    if random.random() < 0.7:  # Some breaks in pathways
                        grid[r][c] = TileType.WALL
        
        # Vertical pathways
        for c in range(3, GameConfig.COLS - 3, 4):
            for r in range(1, GameConfig.ROWS - 1):
                if not self._is_near_start(r, c):
                    if random.random() < 0.7:
                        grid[r][c] = TileType.WALL
        
        # Add decorative garden walls in corners
        corners = [
            (2, 2), (2, GameConfig.COLS - 3),
            (GameConfig.ROWS - 3, 2), (GameConfig.ROWS - 3, GameConfig.COLS - 3)
        ]
        
        for corner_r, corner_c in corners:
            for dr in range(-1, 2):
                for dc in range(-1, 2):
                    r, c = corner_r + dr, corner_c + dc
                    if (0 < r < GameConfig.ROWS - 1 and 0 < c < GameConfig.COLS - 1 and
                        not self._is_near_start(r, c)):
                        grid[r][c] = TileType.WALL
        
        # Add boxes in garden beds
        self._add_boxes_randomly(grid, stage)
        self._clear_start_areas(grid)
        return grid
    
    def _add_boxes_randomly(self, grid: List[List[TileType]], stage: int):
        """Add boxes randomly to empty spaces"""
        box_probability = GameConfig.get_box_probability_for_stage(stage)
        for r in range(1, GameConfig.ROWS - 1):
            for c in range(1, GameConfig.COLS - 1):
                if grid[r][c] == TileType.EMPTY and random.random() < box_probability:
                    grid[r][c] = TileType.BOX
    
    def get_random_pattern(self) -> str:
        """Get random pattern name"""
        return random.choice(list(self.patterns.keys()))
