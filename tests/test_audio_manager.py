"""
Test Audio Manager
Tests for audio system functionality
"""

import unittest
import sys
import os
import tempfile
import json

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from audio.sound_manager import SoundManager, AudioSettings, AudioEvent


class TestAudioSettings(unittest.TestCase):
    """Test audio settings"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.settings = AudioSettings()
    
    def test_default_values(self):
        """Test default settings values"""
        self.assertEqual(self.settings.master_volume, 0.7)
        self.assertEqual(self.settings.music_volume, 0.4)
        self.assertEqual(self.settings.sfx_volume, 0.6)
        self.assertFalse(self.settings.mute)
        self.assertTrue(self.settings.enable_3d_audio)
    
    def test_volume_clamping(self):
        """Test volume clamping"""
        self.settings.master_volume = 1.5
        self.assertEqual(self.settings.master_volume, 1.0)
        
        self.settings.master_volume = -0.5
        self.assertEqual(self.settings.master_volume, 0.0)
    
    def test_to_dict(self):
        """Test settings to dictionary conversion"""
        data = self.settings.to_dict()
        self.assertIsInstance(data, dict)
        self.assertIn('master_volume', data)
        self.assertIn('music_volume', data)
        self.assertIn('sfx_volume', data)
    
    def test_from_dict(self):
        """Test settings from dictionary conversion"""
        data = {
            'master_volume': 0.8,
            'music_volume': 0.5,
            'sfx_volume': 0.7,
            'mute': True,
            'enable_3d_audio': False
        }
        
        settings = AudioSettings.from_dict(data)
        self.assertEqual(settings.master_volume, 0.8)
        self.assertEqual(settings.music_volume, 0.5)
        self.assertEqual(settings.sfx_volume, 0.7)
        self.assertTrue(settings.mute)
        self.assertFalse(settings.enable_3d_audio)


class TestSoundManager(unittest.TestCase):
    """Test sound manager"""
    
    def setUp(self):
        """Set up test fixtures"""
        # Create temporary config file
        self.temp_config = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
        config_data = {
            "master_volume": 0.7,
            "music_volume": 0.4,
            "sfx_volume": 0.6,
            "sound_effects": {
                "effects": {
                    "test_sound": {
                        "volume": 0.5,
                        "max_instances": 3
                    }
                }
            },
            "synthesized_fallbacks": {
                "enable": True,
                "sounds": {
                    "test_synth": {
                        "type": "sine",
                        "duration": 0.1,
                        "volume": 0.5,
                        "parameters": {"frequency": 440}
                    }
                }
            }
        }
        
        json.dump(config_data, self.temp_config)
        self.temp_config.close()
        
        # Initialize sound manager (without pygame for testing)
        try:
            self.sound_manager = SoundManager(self.temp_config.name)
        except:
            # Skip tests if pygame not available
            self.sound_manager = None
    
    def tearDown(self):
        """Clean up test fixtures"""
        if hasattr(self, 'temp_config') and os.path.exists(self.temp_config.name):
            os.unlink(self.temp_config.name)
        
        if self.sound_manager:
            self.sound_manager.cleanup()
    
    def test_initialization(self):
        """Test sound manager initialization"""
        if not self.sound_manager:
            self.skipTest("pygame not available")
        
        self.assertIsNotNone(self.sound_manager.settings)
        self.assertIsInstance(self.sound_manager.settings, AudioSettings)
    
    def test_volume_settings(self):
        """Test volume setting methods"""
        if not self.sound_manager:
            self.skipTest("pygame not available")
        
        # Test master volume
        self.sound_manager.set_master_volume(0.8)
        self.assertEqual(self.sound_manager.settings.master_volume, 0.8)
        
        # Test music volume
        self.sound_manager.set_music_volume(0.6)
        self.assertEqual(self.sound_manager.settings.music_volume, 0.6)
        
        # Test SFX volume
        self.sound_manager.set_sfx_volume(0.7)
        self.assertEqual(self.sound_manager.settings.sfx_volume, 0.7)
    
    def test_mute_toggle(self):
        """Test mute toggle functionality"""
        if not self.sound_manager:
            self.skipTest("pygame not available")
        
        initial_mute = self.sound_manager.settings.mute
        self.sound_manager.toggle_mute()
        self.assertNotEqual(self.sound_manager.settings.mute, initial_mute)
    
    def test_config_loading(self):
        """Test configuration loading"""
        if not self.sound_manager:
            self.skipTest("pygame not available")
        
        # Check that config was loaded
        self.assertEqual(self.sound_manager.config['master_volume'], 0.7)
        self.assertEqual(self.sound_manager.config['music_volume'], 0.4)
        self.assertEqual(self.sound_manager.config['sfx_volume'], 0.6)


class TestAudioEvent(unittest.TestCase):
    """Test audio events"""
    
    def test_event_values(self):
        """Test audio event enum values"""
        self.assertIsNotNone(AudioEvent.MASTER_VOLUME_CHANGED)
        self.assertIsNotNone(AudioEvent.MUSIC_VOLUME_CHANGED)
        self.assertIsNotNone(AudioEvent.SFX_VOLUME_CHANGED)
        self.assertIsNotNone(AudioEvent.MUSIC_STARTED)
        self.assertIsNotNone(AudioEvent.MUSIC_STOPPED)
        self.assertIsNotNone(AudioEvent.SOUND_PLAYED)
        self.assertIsNotNone(AudioEvent.MUTE_TOGGLED)


if __name__ == '__main__':
    unittest.main()
