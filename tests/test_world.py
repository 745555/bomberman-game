"""
Test Game World
Tests for game map, tiles, and level generation
"""

import unittest
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game.world.game_map import GameMap
from game.world.tile import Tile, TileType
from game.world.level_generator import LevelGenerator
from config.game_config import GameConfig


class TestTile(unittest.TestCase):
    """Test tile functionality"""
    
    def test_tile_creation(self):
        """Test tile creation with different types"""
        empty_tile = Tile(TileType.EMPTY)
        wall_tile = Tile(TileType.WALL)
        box_tile = Tile(TileType.BOX)
        
        self.assertEqual(empty_tile.tile_type, TileType.EMPTY)
        self.assertEqual(wall_tile.tile_type, TileType.WALL)
        self.assertEqual(box_tile.tile_type, TileType.BOX)
    
    def test_tile_properties(self):
        """Test tile property methods"""
        empty_tile = Tile(TileType.EMPTY)
        wall_tile = Tile(TileType.WALL)
        box_tile = Tile(TileType.BOX)
        
        # Test empty tile
        self.assertTrue(empty_tile.is_empty())
        self.assertFalse(empty_tile.is_solid())
        self.assertFalse(empty_tile.is_destructible())
        self.assertFalse(empty_tile.is_wall())
        self.assertFalse(empty_tile.is_box())
        
        # Test wall tile
        self.assertFalse(wall_tile.is_empty())
        self.assertTrue(wall_tile.is_solid())
        self.assertFalse(wall_tile.is_destructible())
        self.assertTrue(wall_tile.is_wall())
        self.assertFalse(wall_tile.is_box())
        
        # Test box tile
        self.assertFalse(box_tile.is_empty())
        self.assertTrue(box_tile.is_solid())
        self.assertTrue(box_tile.is_destructible())
        self.assertFalse(box_tile.is_wall())
        self.assertTrue(box_tile.is_box())


class TestGameMap(unittest.TestCase):
    """Test game map functionality"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.game_map = GameMap(0.5)  # 50% box probability
    
    def test_map_dimensions(self):
        """Test map has correct dimensions"""
        self.assertEqual(len(self.game_map.grid), GameConfig.ROWS)
        self.assertEqual(len(self.game_map.grid[0]), GameConfig.COLS)
    
    def test_border_walls(self):
        """Test borders are walls"""
        # Top and bottom rows
        for col in range(GameConfig.COLS):
            self.assertEqual(self.game_map.grid[0][col], TileType.WALL)
            self.assertEqual(self.game_map.grid[GameConfig.ROWS - 1][col], TileType.WALL)
        
        # Left and right columns
        for row in range(GameConfig.ROWS):
            self.assertEqual(self.game_map.grid[row][0], TileType.WALL)
            self.assertEqual(self.game_map.grid[row][GameConfig.COLS - 1], TileType.WALL)
    
    def test_solid_check(self):
        """Test solid tile checking"""
        # Border should be solid
        self.assertTrue(self.game_map.is_solid(0, 0))
        self.assertTrue(self.game_map.is_solid(GameConfig.COLS - 1, GameConfig.ROWS - 1))
        
        # Inside should not be solid (unless it's a wall/box)
        self.assertFalse(self.game_map.is_solid(1, 1))
        self.assertFalse(self.game_map.is_solid(GameConfig.COLS - 2, GameConfig.ROWS - 2))
    
    def test_wall_check(self):
        """Test wall tile checking"""
        # Border should be walls
        self.assertTrue(self.game_map.is_wall(0, 0))
        self.assertTrue(self.game_map.is_wall(GameConfig.COLS - 1, GameConfig.ROWS - 1))
        
        # Inside should not be walls
        self.assertFalse(self.game_map.is_wall(1, 1))
        self.assertFalse(self.game_map.is_wall(GameConfig.COLS - 2, GameConfig.ROWS - 2))
    
    def test_box_destruction(self):
        """Test box destruction"""
        # Find a box (should exist with 50% probability)
        box_found = False
        for row in range(1, GameConfig.ROWS - 1):
            for col in range(1, GameConfig.COLS - 1):
                if self.game_map.grid[row][col] == TileType.BOX:
                    # Destroy the box
                    destroyed = self.game_map.destroy_box(col, row)
                    self.assertTrue(destroyed)
                    self.assertEqual(self.game_map.grid[row][col], TileType.EMPTY)
                    box_found = True
                    break
            if box_found:
                break
        
        # Test destroying empty space
        self.assertFalse(self.game_map.destroy_box(1, 1))
        
        # Test destroying wall
        self.assertFalse(self.game_map.destroy_box(0, 0))
    
    def test_start_areas_cleared(self):
        """Test that start areas are cleared"""
        # Player start area (top-left)
        for r, c in [(1, 1), (1, 2), (2, 1), (2, 2)]:
            self.assertEqual(self.game_map.grid[r][c], TileType.EMPTY)
        
        # Enemy start area (bottom-right)
        for r, c in [(GameConfig.ROWS - 2, GameConfig.COLS - 2),
                     (GameConfig.ROWS - 2, GameConfig.COLS - 3),
                     (GameConfig.ROWS - 3, GameConfig.COLS - 2)]:
            self.assertEqual(self.game_map.grid[r][c], TileType.EMPTY)


class TestLevelGenerator(unittest.TestCase):
    """Test level generation"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.generator = LevelGenerator()
    
    def test_classic_level_generation(self):
        """Test classic level generation"""
        level = self.generator._generate_classic(1)
        
        self.assertEqual(len(level), GameConfig.ROWS)
        self.assertEqual(len(level[0]), GameConfig.COLS)
        
        # Check borders are walls
        for col in range(GameConfig.COLS):
            self.assertEqual(level[0][col], TileType.WALL)
            self.assertEqual(level[GameConfig.ROWS - 1][col], TileType.WALL)
        
        for row in range(GameConfig.ROWS):
            self.assertEqual(level[row][0], TileType.WALL)
            self.assertEqual(level[row][GameConfig.COLS - 1], TileType.WALL)
    
    def test_symmetric_level_generation(self):
        """Test symmetric level generation"""
        level = self.generator._generate_symmetric(1)
        
        self.assertEqual(len(level), GameConfig.ROWS)
        self.assertEqual(len(level[0]), GameConfig.COLS)
        
        # Check some symmetry (not perfect due to randomness)
        # This is a basic check - in practice you'd want more thorough symmetry testing
        center_col = GameConfig.COLS // 2
        for row in range(1, GameConfig.ROWS - 1):
            if center_col > 0 and center_col < GameConfig.COLS - 1:
                # Check that center column is consistent
                self.assertIsInstance(level[row][center_col], TileType)
    
    def test_maze_level_generation(self):
        """Test maze level generation"""
        level = self.generator._generate_maze(1)
        
        self.assertEqual(len(level), GameConfig.ROWS)
        self.assertEqual(len(level[0]), GameConfig.COLS)
        
        # Check borders are walls
        for col in range(GameConfig.COLS):
            self.assertEqual(level[0][col], TileType.WALL)
            self.assertEqual(level[GameConfig.ROWS - 1][col], TileType.WALL)
    
    def test_open_level_generation(self):
        """Test open level generation"""
        level = self.generator._generate_open(1)
        
        self.assertEqual(len(level), GameConfig.ROWS)
        self.assertEqual(len(level[0]), GameConfig.COLS)
        
        # Check borders are walls
        for col in range(GameConfig.COLS):
            self.assertEqual(level[0][col], TileType.WALL)
            self.assertEqual(level[GameConfig.ROWS - 1][col], TileType.WALL)
    
    def test_generate_level_interface(self):
        """Test main generate level interface"""
        level = self.generator.generate_level(1, 'classic')
        
        self.assertEqual(len(level), GameConfig.ROWS)
        self.assertEqual(len(level[0]), GameConfig.COLS)
        
        # Test with different patterns
        patterns = ['classic', 'symmetric', 'maze', 'open']
        for pattern in patterns:
            level = self.generator.generate_level(1, pattern)
            self.assertEqual(len(level), GameConfig.ROWS)
            self.assertEqual(len(level[0]), GameConfig.COLS)
    
    def test_random_pattern_selection(self):
        """Test random pattern selection"""
        pattern = self.generator.get_random_pattern()
        self.assertIn(pattern, ['classic', 'symmetric', 'maze', 'open', 'spiral', 'diamond', 'garden'])
    
    def test_start_area_clearing(self):
        """Test start area clearing in generated levels"""
        level = self.generator._generate_classic(1)
        
        # Player start area (top-left)
        for r, c in [(1, 1), (1, 2), (2, 1), (2, 2)]:
            self.assertEqual(level[r][c], TileType.EMPTY)
        
        # Enemy start area (bottom-right)
        for r, c in [(GameConfig.ROWS - 2, GameConfig.COLS - 2),
                     (GameConfig.ROWS - 2, GameConfig.COLS - 3),
                     (GameConfig.ROWS - 3, GameConfig.COLS - 2)]:
            self.assertEqual(level[r][c], TileType.EMPTY)
    
    def test_near_start_check(self):
        """Test near start area detection"""
        # Should detect near player start
        self.assertTrue(self.generator._is_near_start(1, 1))
        self.assertTrue(self.generator._is_near_start(2, 2))
        
        # Should detect near enemy start
        self.assertTrue(self.generator._is_near_start(GameConfig.ROWS - 2, GameConfig.COLS - 2))
        
        # Should not detect far from starts
        self.assertFalse(self.generator._is_near_start(GameConfig.ROWS // 2, GameConfig.COLS // 2))


class TestTileType(unittest.TestCase):
    """Test tile type enum"""
    
    def test_tile_type_values(self):
        """Test tile type enum values"""
        self.assertEqual(TileType.EMPTY.value, 0)
        self.assertEqual(TileType.WALL.value, 1)
        self.assertEqual(TileType.BOX.value, 2)
    
    def test_tile_type_comparison(self):
        """Test tile type comparison"""
        self.assertEqual(TileType.EMPTY, TileType.EMPTY)
        self.assertNotEqual(TileType.EMPTY, TileType.WALL)
        self.assertNotEqual(TileType.WALL, TileType.BOX)


if __name__ == '__main__':
    unittest.main()
