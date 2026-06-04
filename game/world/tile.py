"""
Tile Types
Defines different tile types for the game map
"""

from enum import Enum


class TileType(Enum):
    """Types of tiles in the game grid"""
    EMPTY = 0
    WALL = 1
    BOX = 2
    DOOR = 3


class Tile:
    """Individual tile in the game map"""
    
    def __init__(self, tile_type: TileType):
        self.tile_type = tile_type
        self.destructible = tile_type == TileType.BOX
        self.solid = tile_type in [TileType.WALL, TileType.BOX]
    
    def is_solid(self) -> bool:
        """Check if tile is solid"""
        return self.solid
    
    def is_destructible(self) -> bool:
        """Check if tile can be destroyed"""
        return self.destructible
    
    def is_wall(self) -> bool:
        """Check if tile is a wall"""
        return self.tile_type == TileType.WALL
    
    def is_box(self) -> bool:
        """Check if tile is a box"""
        return self.tile_type == TileType.BOX
    
    def is_empty(self) -> bool:
        """Check if tile is empty"""
        return self.tile_type == TileType.EMPTY
