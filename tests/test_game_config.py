"""
Test Game Configuration
Tests for game configuration and settings
"""

import unittest
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.game_config import GameConfig


class TestGameConfig(unittest.TestCase):
    """Test game configuration"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.config = GameConfig()
    
    def test_screen_dimensions(self):
        """Test screen dimensions are positive"""
        self.assertGreater(GameConfig.SCREEN_W, 0)
        self.assertGreater(GameConfig.SCREEN_H, 0)
    
    def test_grid_dimensions(self):
        """Test grid dimensions are positive"""
        self.assertGreater(GameConfig.COLS, 0)
        self.assertGreater(GameConfig.ROWS, 0)
    
    def test_tile_size(self):
        """Test tile size is positive"""
        self.assertGreater(GameConfig.TILE_SIZE, 0)
    
    def test_fps(self):
        """Test FPS is positive"""
        self.assertGreater(GameConfig.FPS, 0)
    
    def test_bomb_settings(self):
        """Test bomb settings are valid"""
        self.assertGreater(GameConfig.BOMB_BLAST_RANGE, 0)
        self.assertLess(GameConfig.BOMB_FUSE_MIN, GameConfig.BOMB_FUSE_MAX)
    
    def test_player_settings(self):
        """Test player settings are valid"""
        self.assertGreater(GameConfig.PLAYER_MOVE_COOLDOWN, 0)
        self.assertEqual(len(GameConfig.PLAYER_START_POS), 2)
    
    def test_box_probability_calculation(self):
        """Test box probability calculation"""
        for stage in range(1, 6):
            prob = GameConfig.get_box_probability_for_stage(stage)
            self.assertGreaterEqual(prob, 0.0)
            self.assertLessEqual(prob, 1.0)
    
    def test_enemy_think_range(self):
        """Test enemy think time range"""
        for stage in range(1, 6):
            lo, hi = GameConfig.get_enemy_think_range(stage)
            self.assertGreater(lo, 0)
            self.assertGreater(hi, lo)
    
    def test_max_enemies_calculation(self):
        """Test max enemies calculation"""
        for stage in range(1, 6):
            max_enemies = GameConfig.get_max_enemies_for_stage(stage)
            self.assertGreater(max_enemies, 0)
            self.assertLessEqual(max_enemies, 8)
    
    def test_stage_music_mapping(self):
        """Test stage music mapping"""
        for stage in range(1, 6):
            music = GameConfig.get_stage_music(stage)
            self.assertIsInstance(music, str)
            self.assertGreater(len(music), 0)
    
    def test_config_validation(self):
        """Test configuration validation"""
        self.assertTrue(GameConfig.validate_config())


if __name__ == '__main__':
    unittest.main()
