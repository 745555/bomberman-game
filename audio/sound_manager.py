"""
Main Audio Manager for the Game
Manages loading and playing all sound effects and music
"""

import pygame
import os
import json
import threading
import weakref
import random
import math
import time
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum, auto
from collections import deque
from pathlib import Path

# Logging setup
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class AudioEvent(Enum):
    """Audio events in the game"""
    MASTER_VOLUME_CHANGED = auto()
    MUSIC_VOLUME_CHANGED = auto()
    SFX_VOLUME_CHANGED = auto()
    MUSIC_STARTED = auto()
    MUSIC_STOPPED = auto()
    MUSIC_CHANGED = auto()
    SOUND_PLAYED = auto()
    SOUND_ERROR = auto()
    MUTE_TOGGLED = auto()


@dataclass
class SoundInstance:
    """Instance of a sound being played"""
    sound_name: str
    channel: int
    start_time: float
    volume: float
    position: Optional[Tuple[int, int]] = None  # For 3D audio


@dataclass
class AudioSettings:
    """Audio settings"""
    master_volume: float = 0.7
    music_volume: float = 0.4
    sfx_volume: float = 0.6
    mute: bool = False
    enable_3d_audio: bool = True
    sound_pool_size: int = 32
    
    def __setattr__(self, name, value):
        if name in ('master_volume', 'music_volume', 'sfx_volume'):
            value = max(0.0, min(1.0, float(value)))
        super().__setattr__(name, value)
    
    def to_dict(self) -> dict:
        return {
            'master_volume': self.master_volume,
            'music_volume': self.music_volume,
            'sfx_volume': self.sfx_volume,
            'mute': self.mute,
            'enable_3d_audio': self.enable_3d_audio,
            'sound_pool_size': self.sound_pool_size
        }
    
    @classmethod
    def from_dict(cls, data: dict) -> 'AudioSettings':
        return cls(**data)


class SoundPool:
    """Sound pool for reusing channels"""
    
    def __init__(self, size: int = 32):
        self.size = size
        self.channels: List[Optional[pygame.mixer.Channel]] = []
        self.active_sounds: Dict[int, SoundInstance] = {}
        self.next_channel_id = 0
        self._initialize_pool()
    
    def _initialize_pool(self):
        """Initialize channel pool"""
        pygame.mixer.set_num_channels(self.size)
        for i in range(self.size):
            self.channels.append(pygame.mixer.Channel(i))
    
    def get_channel(self) -> Tuple[int, pygame.mixer.Channel]:
        """Get an available channel"""
        # Search for free channel
        for i, channel in enumerate(self.channels):
            if not channel.get_busy():
                return i, channel
        
        # If all channels are busy, replace the oldest
        if self.active_sounds:
            oldest_id = min(self.active_sounds.keys(), 
                           key=lambda x: self.active_sounds[x].start_time)
            oldest = self.active_sounds[oldest_id]
            del self.active_sounds[oldest_id]
            return oldest.channel, self.channels[oldest.channel]
        
        # Last resort: use first channel
        return 0, self.channels[0]
    
    def register_sound(self, channel_id: int, sound_name: str, volume: float):
        """Register a played sound"""
        instance = SoundInstance(
            sound_name=sound_name,
            channel=channel_id,
            start_time=time.time(),
            volume=volume
        )
        self.active_sounds[channel_id] = instance
    
    def unregister_sound(self, channel_id: int):
        """Unregister a finished sound"""
        if channel_id in self.active_sounds:
            del self.active_sounds[channel_id]
    
    def stop_all(self):
        """Stop all sounds"""
        for channel in self.channels:
            if channel:
                channel.stop()
        self.active_sounds.clear()
    
    def set_volume_for_all(self, volume: float):
        """Set volume for all active channels"""
        for channel_id, instance in self.active_sounds.items():
            if channel_id < len(self.channels) and self.channels[channel_id]:
                self.channels[channel_id].set_volume(volume * instance.volume)


class MusicPlayer:
    """Background music player"""
    
    def __init__(self, config: dict):
        self.config = config
        self.current_track: Optional[str] = None
        self.current_stage: Optional[str] = None
        self.volume = config.get('music_volume', 0.4)
        self.fade_in_ms = config.get('fade_in_ms', 1500)
        self.fade_out_ms = config.get('fade_out_ms', 1000)
        self.crossfade_ms = config.get('crossfade_ms', 500)
        self.is_playing = False
        self._next_track: Optional[str] = None
        self._fade_thread: Optional[threading.Thread] = None
    
    def play_music(self, track_path: str, fade_in: bool = True):
        """Play a music track"""
        full_path = os.path.join("audio", "sounds", track_path)
        
        if not os.path.exists(full_path):
            logger.warning(f"Music file not found: {full_path}")
            return False
        
        try:
            if fade_in and self.is_playing:
                # Fade out current track
                self._fade_out_current()
                self._next_track = full_path
            else:
                pygame.mixer.music.load(full_path)
                pygame.mixer.music.set_volume(self.volume)
                pygame.mixer.music.play(-1, fade_ms=self.fade_in_ms if fade_in else 0)
                self.current_track = full_path
                self.is_playing = True
                logger.info(f"Playing music: {track_path}")
            return True
        except Exception as e:
            logger.error(f"Error playing music {track_path}: {e}")
            return False
    
    def _fade_out_current(self):
        """Fade out current music"""
        if self.is_playing:
            pygame.mixer.music.fadeout(self.fade_out_ms)
            self.is_playing = False
            
            # Schedule playing next track after fade out
            if self._next_track:
                def play_next():
                    time.sleep(self.fade_out_ms / 1000.0)
                    pygame.mixer.music.load(self._next_track)
                    pygame.mixer.music.set_volume(self.volume)
                    pygame.mixer.music.play(-1, fade_ms=self.fade_in_ms)
                    self.current_track = self._next_track
                    self.is_playing = True
                    self._next_track = None
                
                self._fade_thread = threading.Thread(target=play_next, daemon=True)
                self._fade_thread.start()
    
    def stop_music(self, fade_out: bool = True):
        """Stop music"""
        if fade_out:
            pygame.mixer.music.fadeout(self.fade_out_ms)
        else:
            pygame.mixer.music.stop()
        self.is_playing = False
        self.current_track = None
    
    def pause_music(self):
        """Pause music"""
        if self.is_playing:
            pygame.mixer.music.pause()
    
    def unpause_music(self):
        """Unpause music"""
        pygame.mixer.music.unpause()
    
    def set_volume(self, volume: float):
        """Set music volume"""
        self.volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.volume)
    
    def change_music_for_stage(self, stage: int):
        """Change music based on stage"""
        playlists = self.config.get('playlists', {})
        game_playlist = playlists.get('game_playlist', {}).get('tracks', [])
        
        for track in game_playlist:
            track_stage = track.get('stage')
            if track_stage == stage or (stage == 'boss' and track_stage == 'boss'):
                self.play_music(track['file'])
                self.current_stage = str(stage)
                break


class SoundSynthesizer:
    """Synthesize fallback sounds using wave generation"""
    
    def __init__(self, sample_rate: int = 48000):
        self.sample_rate = sample_rate
    
    def generate_sine_wave(self, frequency: float, duration: float, volume: float = 0.5) -> pygame.mixer.Sound:
        """Generate sine wave"""
        n_samples = int(self.sample_rate * duration)
        samples = bytearray()
        
        for i in range(n_samples):
            value = int(32767 * volume * math.sin(2 * math.pi * frequency * i / self.sample_rate))
            samples.extend(value.to_bytes(2, 'little', signed=True))
            samples.extend(value.to_bytes(2, 'little', signed=True))
        
        return pygame.mixer.Sound(buffer=bytes(samples))
    
    def generate_square_wave(self, frequency: float, duration: float, volume: float = 0.5) -> pygame.mixer.Sound:
        """Generate square wave"""
        n_samples = int(self.sample_rate * duration)
        samples = bytearray()
        
        for i in range(n_samples):
            value = 32767 * volume if int(frequency * i / self.sample_rate) % 2 == 0 else -32767 * volume
            samples.extend(int(value).to_bytes(2, 'little', signed=True))
            samples.extend(int(value).to_bytes(2, 'little', signed=True))
        
        return pygame.mixer.Sound(buffer=bytes(samples))
    
    def generate_sawtooth_wave(self, frequency: float, duration: float, volume: float = 0.5) -> pygame.mixer.Sound:
        """Generate sawtooth wave"""
        n_samples = int(self.sample_rate * duration)
        samples = bytearray()
        
        for i in range(n_samples):
            t = (i / self.sample_rate) * frequency
            value = 32767 * volume * (2 * (t - math.floor(t)) - 1)
            samples.extend(int(value).to_bytes(2, 'little', signed=True))
            samples.extend(int(value).to_bytes(2, 'little', signed=True))
        
        return pygame.mixer.Sound(buffer=bytes(samples))
    
    def generate_noise(self, duration: float, volume: float = 0.5, decay: float = 1.0) -> pygame.mixer.Sound:
        """Generate white noise"""
        n_samples = int(self.sample_rate * duration)
        samples = bytearray()
        
        for i in range(n_samples):
            noise = (random.random() * 2 - 1) * volume * 32767
            decay_factor = 1.0 - (i / n_samples) * (1 - decay)
            value = int(noise * decay_factor)
            samples.extend(value.to_bytes(2, 'little', signed=True))
            samples.extend(value.to_bytes(2, 'little', signed=True))
        
        return pygame.mixer.Sound(buffer=bytes(samples))
    
    def generate_sweep(self, start_freq: float, end_freq: float, duration: float, 
                       volume: float = 0.5, waveform: str = 'sine') -> pygame.mixer.Sound:
        """Generate frequency sweep sound"""
        n_samples = int(self.sample_rate * duration)
        samples = bytearray()
        
        for i in range(n_samples):
            t = i / self.sample_rate
            freq = start_freq + (end_freq - start_freq) * (t / duration)
            
            if waveform == 'sine':
                value = 32767 * volume * math.sin(2 * math.pi * freq * t)
            elif waveform == 'square':
                value = 32767 * volume if int(freq * t) % 2 == 0 else -32767 * volume
            else:
                value = 32767 * volume * math.sin(2 * math.pi * freq * t)
            
            samples.extend(int(value).to_bytes(2, 'little', signed=True))
            samples.extend(int(value).to_bytes(2, 'little', signed=True))
        
        return pygame.mixer.Sound(buffer=bytes(samples))
    
    def generate_arpeggio(self, frequencies: List[float], note_duration: float, 
                          volume: float = 0.5, waveform: str = 'sine') -> pygame.mixer.Sound:
        """Generate a sequence of frequencies (arpeggio) like retro games"""
        samples = bytearray()
        
        for freq in frequencies:
            n_samples = int(self.sample_rate * note_duration)
            for i in range(n_samples):
                t = i / self.sample_rate
                if waveform == 'sine':
                    value = int(32767 * volume * math.sin(2 * math.pi * freq * t))
                elif waveform == 'square':
                    value = int(32767 * volume if int(freq * t) % 2 == 0 else -32767 * volume)
                elif waveform == 'sawtooth':
                    t_mod = (t * freq) - math.floor(t * freq)
                    value = int(32767 * volume * (2 * t_mod - 1))
                else:
                    value = int(32767 * volume * math.sin(2 * math.pi * freq * t))
                
                samples.extend(value.to_bytes(2, 'little', signed=True))
                samples.extend(value.to_bytes(2, 'little', signed=True))
                
        return pygame.mixer.Sound(buffer=bytes(samples))


class SoundManager:
    """Main audio manager"""
    
    def __init__(self, config_file: str = "config/audio_config.json"):
        self.config = self._load_config(config_file)
        self.sounds: Dict[str, List[pygame.mixer.Sound]] = {}
        self.sound_pool = SoundPool(self.config.get('sound_pool_size', 32))
        self.music_player = MusicPlayer(self.config)
        self.synthesizer = SoundSynthesizer(
            self.config.get('audio_format', {}).get('sample_rate', 48000)
        )
        self.settings = AudioSettings()
        self._listeners: List[callable] = []
        self._load_settings()
        self._load_all_sounds()
        self._setup_mixer()
        
        logger.info("Audio manager initialized successfully")
    
    def _load_config(self, config_file: str) -> dict:
        """Load audio config from JSON file"""
        try:
            with open(config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                logger.info(f"Config loaded from {config_file}")
                return config
        except FileNotFoundError:
            logger.warning(f"Config file {config_file} not found, using defaults")
            return self._get_default_config()
        except json.JSONDecodeError as e:
            logger.error(f"Error reading config file: {e}")
            return self._get_default_config()
    
    def _get_default_config(self) -> dict:
        """Default configuration"""
        return {
            'master_volume': 0.7,
            'music_volume': 0.4,
            'sfx_volume': 0.6,
            'sound_pool_size': 32,
            'audio_format': {'sample_rate': 48000, 'bit_depth': 16, 'channels': 2},
            'sound_effects': {'effects': {}, 'max_instances_per_sound': 5},
            'synthesized_fallbacks': {'enable': True}
        }
    
    def _setup_mixer(self):
        """Setup audio mixer"""
        # Mixer is already initialized in main.py with 16-bit audio
        # Just log the current configuration
        audio_format = self.config.get('audio_format', {})
        sample_rate = audio_format.get('sample_rate', 48000)
        bit_depth = audio_format.get('bit_depth', 16)  # Force 16-bit for compatibility
        channels = audio_format.get('channels', 2)
        
        logger.info(f"Using mixer configuration: {sample_rate}Hz, {bit_depth}bit, {channels} channels")
    
    def _load_settings(self):
        """Load saved settings"""
        settings_file = "audio_settings.json"
        if os.path.exists(settings_file):
            try:
                with open(settings_file, 'r') as f:
                    data = json.load(f)
                    self.settings = AudioSettings.from_dict(data)
                    logger.info("Audio settings loaded")
            except Exception as e:
                logger.error(f"Error loading settings: {e}")
    
    def _save_settings(self):
        """Save current settings"""
        settings_file = "audio_settings.json"
        try:
            with open(settings_file, 'w') as f:
                json.dump(self.settings.to_dict(), f, indent=2)
            logger.info("Audio settings saved")
        except Exception as e:
            logger.error(f"Error saving settings: {e}")
    
    def _load_all_sounds(self):
        """Load all sound effects"""
        effects_config = self.config.get('sound_effects', {}).get('effects', {})
        
        for sound_name, sound_config in effects_config.items():
            self.sounds[sound_name] = []
            
            # Handle single file or multiple files
            files = sound_config.get('files', [sound_config.get('file', '')])
            files = [f for f in files if f]  # Remove empty values
            
            for file in files:
                file_path = os.path.join("audio", "sounds", file)
                if os.path.exists(file_path):
                    try:
                        sound = pygame.mixer.Sound(file_path)
                        sound.set_volume(sound_config.get('volume', 0.7))
                        self.sounds[sound_name].append(sound)
                        logger.info(f"Sound loaded: {sound_name} -> {file}")
                    except Exception as e:
                        logger.error(f"Error loading {file}: {e}")
                        self._create_fallback_sound(sound_name, sound_config)
                else:
                    logger.warning(f"Sound file not found: {file_path}")
                    self._create_fallback_sound(sound_name, sound_config)
    
    def _create_fallback_sound(self, sound_name: str, sound_config: dict):
        """Create fallback sound if file doesn't exist"""
        if not self.config.get('synthesized_fallbacks', {}).get('enable', True):
            return
        
        fallback_name = sound_config.get('fallback', f"{sound_name}_synth")
        fallbacks = self.config.get('synthesized_fallbacks', {}).get('sounds', {})
        
        if fallback_name in fallbacks:
            fb_config = fallbacks[fallback_name]
            sound_type = fb_config.get('type', 'sine')
            duration = fb_config.get('duration', 0.3)
            volume = fb_config.get('volume', 0.5)
            
            if sound_type == 'sine':
                freq = fb_config.get('parameters', {}).get('frequency', 440)
                sound = self.synthesizer.generate_sine_wave(freq, duration, volume)
            elif sound_type == 'square':
                freq = fb_config.get('parameters', {}).get('frequency', 440)
                sound = self.synthesizer.generate_square_wave(freq, duration, volume)
            elif sound_type == 'noise':
                decay = fb_config.get('parameters', {}).get('decay', 0.7)
                sound = self.synthesizer.generate_noise(duration, volume, decay)
            elif sound_type == 'sweep':
                start = fb_config.get('parameters', {}).get('frequency_start', 440)
                end = fb_config.get('parameters', {}).get('frequency_end', 220)
                waveform = fb_config.get('parameters', {}).get('waveform', 'sine')
                sound = self.synthesizer.generate_sweep(start, end, duration, volume, waveform)
            elif sound_type == 'arpeggio':
                frequencies = fb_config.get('parameters', {}).get('frequencies', [440, 880])
                note_dur = fb_config.get('parameters', {}).get('note_duration', 0.1)
                waveform = fb_config.get('parameters', {}).get('waveform', 'sine')
                sound = self.synthesizer.generate_arpeggio(frequencies, note_dur, volume, waveform)
            else:
                sound = self.synthesizer.generate_sine_wave(440, duration, volume)
            
            self.sounds[sound_name].append(sound)
            logger.info(f"Created fallback sound for: {sound_name}")
    
    def play_sound(self, sound_name: str, volume: float = None, 
                   position: Optional[Tuple[int, int]] = None) -> Optional[int]:
        """Play a sound effect"""
        if self.settings.mute:
            return None
        
        if sound_name not in self.sounds or not self.sounds[sound_name]:
            logger.warning(f"Sound {sound_name} not available")
            return None
        
        # Choose random sound if multiple versions
        sound = random.choice(self.sounds[sound_name])
        
        # Calculate final volume
        final_volume = self.settings.master_volume * self.settings.sfx_volume
        if volume is not None:
            final_volume *= volume
        
        # Get available channel
        channel_id, channel = self.sound_pool.get_channel()
        
        # Play sound
        sound.set_volume(final_volume)
        channel.play(sound)
        
        # Register played sound
        self.sound_pool.register_sound(channel_id, sound_name, final_volume)
        
        # Apply 3D effect if needed
        if self.settings.enable_3d_audio and position:
            self._apply_3d_audio(channel, position, final_volume)
        
        # Notify listeners
        self._notify_listeners(AudioEvent.SOUND_PLAYED, sound_name)
        
        return channel_id
    
    def _apply_3d_audio(self, channel: pygame.mixer.Channel, 
                        position: Tuple[int, int], volume: float):
        """Apply 3D audio effect"""
        # Calculate distance from screen center
        screen_center = (640, 360)  # Default screen center
        dx = position[0] - screen_center[0]
        distance = math.sqrt(dx**2 + (position[1] - screen_center[1])**2)
        max_distance = 640
        
        # Volume attenuation based on distance
        distance_factor = max(0.3, 1.0 - (distance / max_distance))
        channel.set_volume(volume * distance_factor)
        
        # Pan left/right
        pan = max(-1.0, min(1.0, dx / max_distance))
        left_vol = volume * distance_factor * (1.0 - max(0, pan))
        right_vol = volume * distance_factor * (1.0 + min(0, pan))
        channel.set_volume(left_vol, right_vol)
    
    def play_music(self, track_name: str, fade_in: bool = True):
        """Play background music"""
        if self.settings.mute:
            return
        
        tracks = self.config.get('music', {}).get('playlists', {})
        for playlist in tracks.values():
            for track in playlist.get('tracks', []):
                if track.get('file') == track_name or track.get('stage') == track_name:
                    self.music_player.play_music(track['file'], fade_in)
                    self._notify_listeners(AudioEvent.MUSIC_STARTED, track_name)
                    return
        
        logger.warning(f"Music track {track_name} not found")
    
    def change_music_for_stage(self, stage: int):
        """Change music based on stage"""
        self.music_player.change_music_for_stage(stage)
        self._notify_listeners(AudioEvent.MUSIC_CHANGED, stage)
    
    def stop_music(self, fade_out: bool = True):
        """Stop music"""
        self.music_player.stop_music(fade_out)
        self._notify_listeners(AudioEvent.MUSIC_STOPPED, None)
    
    def pause_music(self):
        """Pause music"""
        self.music_player.pause_music()
    
    def resume_music(self):
        """Resume music"""
        self.music_player.unpause_music()
    
    def set_master_volume(self, volume: float):
        """Set master volume"""
        self.settings.master_volume = max(0.0, min(1.0, volume))
        self._save_settings()
        self._notify_listeners(AudioEvent.MASTER_VOLUME_CHANGED, volume)
    
    def set_music_volume(self, volume: float):
        """Set music volume"""
        self.settings.music_volume = max(0.0, min(1.0, volume))
        self.music_player.set_volume(self.settings.master_volume * self.settings.music_volume)
        self._save_settings()
        self._notify_listeners(AudioEvent.MUSIC_VOLUME_CHANGED, volume)
    
    def set_sfx_volume(self, volume: float):
        """Set SFX volume"""
        self.settings.sfx_volume = max(0.0, min(1.0, volume))
        self._save_settings()
        self._notify_listeners(AudioEvent.SFX_VOLUME_CHANGED, volume)
    
    def toggle_mute(self):
        """Toggle mute"""
        self.settings.mute = not self.settings.mute
        if self.settings.mute:
            self.sound_pool.stop_all()
            self.stop_music(fade_out=False)
        else:
            self.resume_music()
        self._save_settings()
        self._notify_listeners(AudioEvent.MUTE_TOGGLED, self.settings.mute)
    
    def stop_all_sounds(self):
        """Stop all sound effects"""
        self.sound_pool.stop_all()
    
    def add_listener(self, callback: callable):
        """Add event listener"""
        self._listeners.append(callback)
    
    def remove_listener(self, callback: callable):
        """Remove listener"""
        if callback in self._listeners:
            self._listeners.remove(callback)
    
    def _notify_listeners(self, event: AudioEvent, data: Any):
        """Notify listeners of event"""
        for listener in self._listeners:
            try:
                listener(event, data)
            except Exception as e:
                logger.error(f"Error notifying listener: {e}")
    
    def get_current_music(self) -> Optional[str]:
        """Get current music"""
        return self.music_player.current_track
    
    def is_music_playing(self) -> bool:
        """Check if music is playing"""
        return self.music_player.is_playing
    
    def get_settings(self) -> AudioSettings:
        """Get current settings"""
        return self.settings
    
    def cleanup(self):
        """Cleanup resources"""
        self.stop_all_sounds()
        self.stop_music()
        logger.info("Audio resources cleaned up")


class AudioControls:
    """Audio controls for UI"""
    
    def __init__(self, sound_manager: SoundManager):
        self.sound_manager = sound_manager
        self.volume_sliders = {}
    
    def create_volume_slider(self, x: int, y: int, width: int, height: int, 
                             audio_type: str) -> pygame.Rect:
        """Create volume slider"""
        rect = pygame.Rect(x, y, width, height)
        self.volume_sliders[audio_type] = rect
        return rect
    
    def draw_volume_slider(self, surface: pygame.Surface, audio_type: str, 
                           font: pygame.font.Font):
        """Draw volume slider"""
        if audio_type not in self.volume_sliders:
            return
        
        rect = self.volume_sliders[audio_type]
        
        # Get current value
        if audio_type == 'master':
            volume = self.sound_manager.settings.master_volume
        elif audio_type == 'music':
            volume = self.sound_manager.settings.music_volume
        elif audio_type == 'sfx':
            volume = self.sound_manager.settings.sfx_volume
        else:
            return
        
        # Draw background
        pygame.draw.rect(surface, (50, 50, 50), rect)
        
        # Draw progress bar
        filled_width = int(rect.width * volume)
        filled_rect = pygame.Rect(rect.x, rect.y, filled_width, rect.height)
        pygame.draw.rect(surface, (100, 200, 100), filled_rect)
        
        # Draw border
        pygame.draw.rect(surface, (150, 150, 150), rect, 2)
        
        # Draw text
        text = font.render(f"{audio_type.upper()}: {int(volume * 100)}%", True, (255, 255, 255))
        text_rect = text.get_rect(midleft=(rect.x + 5, rect.centery))
        surface.blit(text, text_rect)
    
    def handle_slider_click(self, pos: Tuple[int, int], audio_type: str) -> bool:
        """Handle slider click"""
        if audio_type not in self.volume_sliders:
            return False
        
        rect = self.volume_sliders[audio_type]
        if rect.collidepoint(pos):
            # Calculate percentage from slider
            relative_x = pos[0] - rect.x
            volume = max(0.0, min(1.0, relative_x / rect.width))
            
            # Apply change
            if audio_type == 'master':
                self.sound_manager.set_master_volume(volume)
            elif audio_type == 'music':
                self.sound_manager.set_music_volume(volume)
            elif audio_type == 'sfx':
                self.sound_manager.set_sfx_volume(volume)
            
            return True
        return False
    
    def draw_mute_button(self, surface: pygame.Surface, x: int, y: int, 
                         size: int, font: pygame.font.Font) -> pygame.Rect:
        """Draw mute button"""
        rect = pygame.Rect(x, y, size, size)
        
        color = (100, 100, 100) if self.sound_manager.settings.mute else (100, 200, 100)
        pygame.draw.rect(surface, color, rect, border_radius=5)
        pygame.draw.rect(surface, (200, 200, 200), rect, 2, border_radius=5)
        
        icon = "MUTE" if self.sound_manager.settings.mute else "SOUND"
        text = font.render(icon, True, (255, 255, 255))
        text_rect = text.get_rect(center=rect.center)
        surface.blit(text, text_rect)
        
        return rect
