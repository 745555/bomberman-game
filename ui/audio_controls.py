"""
Audio Controls
Audio settings and controls interface
"""

import pygame
from typing import Optional
from config.game_config import GameConfig
from config.colors import Colors
from ui.menu import Menu, Button, Slider, Toggle


class AudioControlsMenu(Menu):
    """Audio controls menu"""
    
    def __init__(self):
        super().__init__("AUDIO CONTROLS", 450, 480)
        self.sliders = []
        self.toggles = []
        self.sound_manager = None
        
        # Create audio controls
        self._create_audio_controls()
        
        # Add menu buttons
        test_sound_btn = self.add_button("Test Sound", self._test_sound)
        test_music_btn = self.add_button("Test Music", self._test_music)
        back_btn = self.add_button("Back", self._back)
        
        # Reposition buttons horizontally at the bottom to avoid overlap
        btn_y = self.rect.bottom - 60
        btn_w = 120
        
        test_sound_btn.rect = pygame.Rect(self.rect.centerx - 190, btn_y, btn_w, 40)
        test_music_btn.rect = pygame.Rect(self.rect.centerx - 60, btn_y, btn_w, 40)
        back_btn.rect = pygame.Rect(self.rect.centerx + 70, btn_y, btn_w, 40)
    
    def _create_audio_controls(self):
        """Create audio control widgets"""
        x = self.rect.x + 50
        y = self.rect.y + 80
        
        # Volume sliders (increased width to 350 for premium feel)
        self.master_volume_slider = Slider(x, y, 350, 15, 0, 1, 0.7, "Master Volume")
        self.master_volume_slider.callback = self._on_master_volume_change
        self.sliders.append(self.master_volume_slider)
        
        self.music_volume_slider = Slider(x, y + 60, 350, 15, 0, 1, 0.4, "Music Volume")
        self.music_volume_slider.callback = self._on_music_volume_change
        self.sliders.append(self.music_volume_slider)
        
        self.sfx_volume_slider = Slider(x, y + 120, 350, 15, 0, 1, 0.6, "SFX Volume")
        self.sfx_volume_slider.callback = self._on_sfx_volume_change
        self.sliders.append(self.sfx_volume_slider)
        
        # Audio toggles (aligned horizontally in a single row)
        self.audio_enabled_toggle = Toggle(self.rect.x + 50, self.rect.y + 280, 50, 20, "Audio", True)
        self.audio_enabled_toggle.callback = self._on_audio_enabled_change
        self.toggles.append(self.audio_enabled_toggle)
        
        self.mute_toggle = Toggle(self.rect.x + 190, self.rect.y + 280, 50, 20, "Mute", False)
        self.mute_toggle.callback = self._on_mute_change
        self.toggles.append(self.mute_toggle)
        
        # 3D Audio toggle
        self.audio_3d_toggle = Toggle(self.rect.x + 310, self.rect.y + 280, 50, 20, "3D Audio", True)
        self.audio_3d_toggle.callback = self._on_3d_audio_change
        self.toggles.append(self.audio_3d_toggle)
    
    def update(self, mouse_pos: tuple, mouse_pressed: bool, dt_sec: float = 0.016, sound_manager=None):
        """Update audio controls"""
        super().update(mouse_pos, mouse_pressed, dt_sec, sound_manager)
        
        if not self.visible:
            return
        
        # Update sliders
        for slider in self.sliders:
            slider.update(mouse_pos, mouse_pressed, dt_sec)
            
        # Update toggles
        for toggle in self.toggles:
            toggle.update(mouse_pos, dt_sec)
    
    def handle_click(self, mouse_pos: tuple, sound_manager=None) -> bool:
        """Handle mouse clicks"""
        if not self.visible or self.transition_progress < 0.95:
            return False
            
        # Handle toggle clicks
        for toggle in self.toggles:
            if toggle.handle_click(mouse_pos, sound_manager):
                return True
        
        # Handle button clicks
        return super().handle_click(mouse_pos, sound_manager)
    
    def draw(self, surface):
        """Draw the audio controls menu"""
        if not self.visible:
            return
            
        super().draw(surface)
        
        t = self.transition_progress
        scale = 0.8 + 0.2 * t
        drawn_rect = pygame.Rect(
            self.rect.centerx - int(self.width * scale) // 2,
            self.rect.centery - int(self.height * scale) // 2,
            int(self.width * scale),
            int(self.height * scale)
        )
        
        # Draw sliders scaled
        for slider in self.sliders:
            orig_offset_y = slider.rect.y - self.rect.y
            orig_offset_x = slider.rect.x - self.rect.x
            original_rect = slider.rect.copy()
            
            slider.rect.x = drawn_rect.x + int(orig_offset_x * scale)
            slider.rect.y = drawn_rect.y + int(orig_offset_y * scale)
            slider.rect.width = int(original_rect.width * scale)
            slider.rect.height = int(original_rect.height * scale)
            
            slider.draw(surface, self.font_medium)
            slider.rect = original_rect
        
        # Draw toggles scaled
        for toggle in self.toggles:
            orig_offset_y = toggle.rect.y - self.rect.y
            orig_offset_x = toggle.rect.x - self.rect.x
            original_rect = toggle.rect.copy()
            
            toggle.rect.x = drawn_rect.x + int(orig_offset_x * scale)
            toggle.rect.y = drawn_rect.y + int(orig_offset_y * scale)
            toggle.rect.width = int(original_rect.width * scale)
            toggle.rect.height = int(original_rect.height * scale)
            
            toggle.draw(surface, self.font_medium)
            toggle.rect = original_rect
        
        # Draw audio status scaled
        if self.sound_manager:
            self._draw_audio_status(surface, scale, drawn_rect)
    
    def _draw_audio_status(self, surface, scale=1.0, drawn_rect=None):
        """Draw current audio status scaled"""
        if drawn_rect is None:
            drawn_rect = self.rect
            
        orig_y = (self.rect.y + 325) - self.rect.y
        orig_x = (self.rect.x + 40) - self.rect.x
        
        x = drawn_rect.x + int(orig_x * scale)
        y = drawn_rect.y + int(orig_y * scale)
        w = int(370 * scale)
        h = int(65 * scale)
        
        # Draw status box
        status_rect = pygame.Rect(x, y, w, h)
        pygame.draw.rect(surface, (25, 25, 25), status_rect, border_radius=6)
        pygame.draw.rect(surface, (60, 60, 60), status_rect, 1, border_radius=6)
        
        # Current music
        current_music = self.sound_manager.get_current_music()
        if current_music:
            music_text = f"Now Playing: {current_music.split('/')[-1]}"
        else:
            music_text = "No music playing"
        
        music_surface = self.font_small.render(music_text, True, Colors.TEXT_LIGHT)
        surface.blit(music_surface, (x + int(15 * scale), y + int(12 * scale)))
        
        # Audio format info
        format_text = f"Format: 48000Hz, 24-bit, Stereo"
        format_surface = self.font_small.render(format_text, True, Colors.TEXT_LIGHT)
        surface.blit(format_surface, (x + int(15 * scale), y + int(37 * scale)))
    
    def _on_master_volume_change(self, value: float):
        """Handle master volume change"""
        if self.sound_manager:
            self.sound_manager.set_master_volume(value)
    
    def _on_music_volume_change(self, value: float):
        """Handle music volume change"""
        if self.sound_manager:
            self.sound_manager.set_music_volume(value)
    
    def _on_sfx_volume_change(self, value: float):
        """Handle SFX volume change"""
        if self.sound_manager:
            self.sound_manager.set_sfx_volume(value)
    
    def _on_audio_enabled_change(self, state: bool):
        """Handle audio enabled toggle"""
        if self.sound_manager:
            if not state:
                self.sound_manager.stop_all_sounds()
                self.sound_manager.stop_music()
    
    def _on_mute_change(self, state: bool):
        """Handle mute toggle"""
        if self.sound_manager:
            current_mute = self.sound_manager.settings.mute
            if current_mute != state:
                self.sound_manager.toggle_mute()
    
    def _on_3d_audio_change(self, state: bool):
        """Handle 3D audio toggle"""
        if self.sound_manager:
            self.sound_manager.settings.enable_3d_audio = state
    
    def _test_sound(self):
        """Test sound effect"""
        if self.sound_manager:
            self.sound_manager.play_sound('explosion')
    
    def _test_music(self):
        """Test music playback"""
        if self.sound_manager:
            if self.sound_manager.is_music_playing():
                self.sound_manager.stop_music()
            else:
                self.sound_manager.play_music('music/menu_music.mp3')
    
    def _back(self):
        """Go back to main menu"""
        self.hide()
        if hasattr(self, 'main_menu'):
            self.main_menu.show()
    
    def set_sound_manager(self, sound_manager):
        """Set reference to sound manager"""
        self.sound_manager = sound_manager
        
        # Load current audio settings
        settings = sound_manager.get_settings()
        self.master_volume_slider.set_value(settings.master_volume)
        self.music_volume_slider.set_value(settings.music_volume)
        self.sfx_volume_slider.set_value(settings.sfx_volume)
        self.mute_toggle.set_state(settings.mute)
        self.audio_3d_toggle.set_state(settings.enable_3d_audio)
    
    def set_main_menu(self, main_menu):
        """Set reference to main menu"""
        self.main_menu = main_menu
    
    def refresh_settings(self):
        """Refresh settings from sound manager"""
        if self.sound_manager:
            settings = self.sound_manager.get_settings()
            self.master_volume_slider.set_value(settings.master_volume)
            self.music_volume_slider.set_value(settings.music_volume)
            self.sfx_volume_slider.set_value(settings.sfx_volume)
            self.mute_toggle.set_state(settings.mute)
            self.audio_3d_toggle.set_state(settings.enable_3d_audio)


class AudioVisualizer:
    """Audio visualizer for showing audio levels"""
    
    def __init__(self, x: int, y: int, width: int, height: int):
        self.rect = pygame.Rect(x, y, width, height)
        self.bars = 20
        self.bar_width = width // self.bars
        self.levels = [0.0] * self.bars
        self.target_levels = [0.0] * self.bars
        self.color = Colors.POWER
    
    def update(self, dt: float):
        """Update visualizer levels"""
        # Simulate audio levels (would connect to actual audio in real implementation)
        import random
        for i in range(self.bars):
            if random.random() < 0.1:  # Random beat
                self.target_levels[i] = random.uniform(0.3, 1.0)
            else:
                self.target_levels[i] *= 0.95  # Decay
            
            # Smooth transition
            self.levels[i] += (self.target_levels[i] - self.levels[i]) * dt * 5
    
    def draw(self, surface):
        """Draw the visualizer"""
        # Draw background
        pygame.draw.rect(surface, Colors.HUD_BG, self.rect)
        pygame.draw.rect(surface, Colors.WALL_BORDER, self.rect, 1)
        
        # Draw bars
        for i, level in enumerate(self.levels):
            if level > 0.01:
                bar_height = int(self.rect.height * level)
                bar_x = self.rect.x + i * self.bar_width
                bar_y = self.rect.bottom - bar_height
                
                # Color based on level
                if level > 0.8:
                    color = Colors.HEART
                elif level > 0.5:
                    color = Colors.WARNING
                else:
                    color = self.color
                
                pygame.draw.rect(surface, color, 
                               (bar_x, bar_y, self.bar_width - 2, bar_height))
    
    def set_level(self, bar_index: int, level: float):
        """Set specific bar level"""
        if 0 <= bar_index < self.bars:
            self.target_levels[bar_index] = max(0.0, min(1.0, level))


class SoundTestPanel:
    """Panel for testing different sounds"""
    
    def __init__(self, x: int, y: int, width: int, height: int):
        self.rect = pygame.Rect(x, y, width, height)
        self.sound_buttons = []
        self.sound_manager = None
        
        # Create sound test buttons
        self._create_sound_buttons()
    
    def _create_sound_buttons(self):
        """Create buttons for testing sounds"""
        sounds = [
            ("Explosion", "explosion"),
            ("Place Bomb", "place_bomb"),
            ("Move", "move"),
            ("Box Break", "box_break"),
            ("Enemy Death", "enemy_death"),
            ("Powerup", "powerup"),
            ("Card Collect", "card_collect")
        ]
        
        x = self.rect.x + 10
        y = self.rect.y + 10
        button_width = 100
        button_height = 25
        margin = 5
        
        for i, (label, sound_name) in enumerate(sounds):
            button_x = x + (i % 3) * (button_width + margin)
            button_y = y + (i // 3) * (button_height + margin)
            
            button = Button(button_x, button_y, button_width, button_height,
                          label, lambda s=sound_name: self._play_sound(s))
            self.sound_buttons.append(button)
    
    def _play_sound(self, sound_name: str):
        """Play a test sound"""
        if self.sound_manager:
            self.sound_manager.play_sound(sound_name)
    
    def update(self, mouse_pos: tuple, mouse_pressed: bool):
        """Update sound test panel"""
        for button in self.sound_buttons:
            button.update(mouse_pos, mouse_pressed)
    
    def handle_click(self, mouse_pos: tuple) -> bool:
        """Handle mouse clicks"""
        for button in self.sound_buttons:
            if button.handle_click(mouse_pos):
                return True
        return False
    
    def draw(self, surface, font: pygame.font.Font):
        """Draw the sound test panel"""
        # Draw background
        pygame.draw.rect(surface, Colors.HUD_BG, self.rect)
        pygame.draw.rect(surface, Colors.WALL_BORDER, self.rect, 2)
        
        # Draw title
        title = "Sound Test"
        title_surface = font.render(title, True, Colors.TEXT_LIGHT)
        title_rect = title_surface.get_rect(centerx=self.rect.centerx, y=self.rect.y + 5)
        surface.blit(title_surface, title_rect)
        
        # Draw buttons
        for button in self.sound_buttons:
            button.draw(surface, font)
    
    def set_sound_manager(self, sound_manager):
        """Set reference to sound manager"""
        self.sound_manager = sound_manager
