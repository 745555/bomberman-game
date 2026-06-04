"""
Test Game Entities
Tests for player, enemies, bombs, and cards
"""

import unittest
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from game.entities.player import Player
from game.entities.enemy import Enemy
from game.entities.bomb import Bomb
from game.entities.card import Card, CardType
from game.world.tile import TileType


class TestPlayer(unittest.TestCase):
    """Test player entity"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.player = Player(1, 1)
    
    def test_initialization(self):
        """Test player initialization"""
        self.assertEqual(self.player.grid_col, 1)
        self.assertEqual(self.player.grid_row, 1)
        self.assertTrue(self.player.alive)
        self.assertEqual(self.player.lives, 1)
        self.assertEqual(self.player.score, 0)
        self.assertEqual(self.player.bomb_power, 1)
        self.assertEqual(self.player.max_bombs, 1)
        self.assertEqual(self.player.placed_bombs, 0)
    
    def test_movement(self):
        """Test player movement"""
        # Mock game map
        class MockMap:
            def is_solid(self, col, row):
                return False
        
        game_map = MockMap()
        bombs_positions = set()
        
        # Test valid movement
        initial_col = self.player.grid_col
        self.player.try_move(1, 0, game_map, bombs_positions)
        self.assertEqual(self.player.grid_col, initial_col + 1)
        
        # Test movement cooldown
        self.assertFalse(self.player.try_move(1, 0, game_map, bombs_positions))
    
    def test_bomb_management(self):
        """Test bomb placement and management"""
        # Test can place bomb
        self.assertTrue(self.player.can_place_bomb())
        
        # Test add bomb
        self.player.add_bomb()
        self.assertEqual(self.player.placed_bombs, 1)
        
        # Test cannot place when at max
        self.player.placed_bombs = self.player.max_bombs
        self.assertFalse(self.player.can_place_bomb())
        
        # Test remove bomb
        self.player.remove_bomb()
        self.assertEqual(self.player.placed_bombs, 0)
    
    def test_damage_and_lives(self):
        """Test damage system and lives"""
        # Test damage without death
        self.player.lives = 2
        died = self.player.take_damage()
        self.assertFalse(died)
        self.assertEqual(self.player.lives, 1)
        self.assertTrue(self.player.alive)
        
        # Test death
        died = self.player.take_damage()
        self.assertTrue(died)
        self.assertFalse(self.player.alive)
    
    def test_power_ups(self):
        """Test power-up collection"""
        # Test shield
        self.player.collect_card(CardType.SHIELD)
        self.assertTrue(self.player.active_powers['shield'])
        self.assertGreater(self.player.active_powers['shield_timer'], 0)
        
        # Test bomb power
        initial_power = self.player.bomb_power
        self.player.collect_card(CardType.BOMB_POWER)
        self.assertEqual(self.player.bomb_power, initial_power + 1)
        
        # Test extra bomb
        initial_max = self.player.max_bombs
        self.player.collect_card(CardType.EXTRA_BOMB)
        self.assertEqual(self.player.max_bombs, initial_max + 1)
        
        # Test heart
        initial_lives = self.player.lives
        self.player.collect_card(CardType.HEART)
        self.assertEqual(self.player.lives, initial_lives + 1)


class TestEnemy(unittest.TestCase):
    """Test enemy entity"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.enemy = Enemy(5, 5, "normal")
        self.aggressive_enemy = Enemy(7, 7, "aggressive")
    
    def test_initialization(self):
        """Test enemy initialization"""
        self.assertEqual(self.enemy.grid_col, 5)
        self.assertEqual(self.enemy.grid_row, 5)
        self.assertTrue(self.enemy.alive)
        self.assertEqual(self.enemy.enemy_type, "normal")
    
    def test_slow_effect(self):
        """Test slow effect on enemies"""
        self.assertFalse(self.enemy.slowed)
        
        self.enemy.apply_slow()
        self.assertTrue(self.enemy.slowed)
        self.assertGreater(self.enemy.slowed_timer, 0)
    
    def test_movement(self):
        """Test enemy movement"""
        # Mock game map
        class MockMap:
            def is_solid(self, col, row):
                return False
        
        game_map = MockMap()
        bombs_positions = set()
        player_col, player_row = 3, 3
        
        # Test movement (should not crash)
        self.enemy.update(game_map, bombs_positions, 100, 1.0, player_col, player_row, (300, 600))
        self.assertTrue(self.enemy.alive)


class TestBomb(unittest.TestCase):
    """Test bomb entity"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.bomb = Bomb(3, 3, 2000, 2)
    
    def test_initialization(self):
        """Test bomb initialization"""
        self.assertEqual(self.bomb.grid_col, 3)
        self.assertEqual(self.bomb.grid_row, 3)
        self.assertEqual(self.bomb.fuse_remaining, 2000)
        self.assertEqual(self.bomb.power, 2)
    
    def test_fuse_update(self):
        """Test bomb fuse countdown"""
        initial_fuse = self.bomb.fuse_remaining
        
        # Update with time scale 1.0
        exploded = self.bomb.update(100, 1.0)
        self.assertFalse(exploded)
        self.assertEqual(self.bomb.fuse_remaining, initial_fuse - 100)
        
        # Update with time scale 0.5 (slow motion)
        exploded = self.bomb.update(100, 0.5)
        self.assertFalse(exploded)
        self.assertEqual(self.bomb.fuse_remaining, initial_fuse - 150)
        
        # Test explosion
        self.bomb.fuse_remaining = 50
        exploded = self.bomb.update(100, 1.0)
        self.assertTrue(exploded)
    
    def test_pulse_effect(self):
        """Test bomb pulse visual effect"""
        pulse = self.bomb.get_pulse_size()
        self.assertIsInstance(pulse, float)
        self.assertGreater(pulse, 0.0)


class TestCard(unittest.TestCase):
    """Test card entity"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.shield_card = Card(2, 2, CardType.SHIELD)
        self.bomb_card = Card(3, 3, CardType.BOMB_POWER)
    
    def test_initialization(self):
        """Test card initialization"""
        self.assertEqual(self.shield_card.grid_col, 2)
        self.assertEqual(self.shield_card.grid_row, 2)
        self.assertEqual(self.shield_card.card_type, CardType.SHIELD)
        self.assertTrue(self.shield_card.life)
    
    def test_update(self):
        """Test card animation update"""
        initial_phase = self.shield_card.animation_phase
        self.shield_card.update(16)  # One frame at 60 FPS
        self.assertNotEqual(self.shield_card.animation_phase, initial_phase)
    
    def test_icon_text(self):
        """Test card icon text generation"""
        shield_text = self.shield_card._get_icon_text()
        self.assertIsInstance(shield_text, str)
        self.assertEqual(shield_text, "S")
        
        bomb_text = self.bomb_card._get_icon_text()
        self.assertEqual(bomb_text, "B")


class TestCardType(unittest.TestCase):
    """Test card type enum"""
    
    def test_card_types(self):
        """Test all card types exist"""
        self.assertIsNotNone(CardType.SHIELD)
        self.assertIsNotNone(CardType.BOMB_POWER)
        self.assertIsNotNone(CardType.EXTRA_BOMB)
        self.assertIsNotNone(CardType.SPEED)
        self.assertIsNotNone(CardType.HEART)
        self.assertIsNotNone(CardType.DOUBLE_SCORE)
        self.assertIsNotNone(CardType.SLOW_ENEMY)
    
    def test_card_type_values(self):
        """Test card type values"""
        self.assertEqual(CardType.SHIELD.value, "shield")
        self.assertEqual(CardType.BOMB_POWER.value, "bomb_power")
        self.assertEqual(CardType.EXTRA_BOMB.value, "extra_bomb")
        self.assertEqual(CardType.SPEED.value, "speed")
        self.assertEqual(CardType.HEART.value, "heart")
        self.assertEqual(CardType.DOUBLE_SCORE.value, "double_score")
        self.assertEqual(CardType.SLOW_ENEMY.value, "slow_enemy")


if __name__ == '__main__':
    unittest.main()
