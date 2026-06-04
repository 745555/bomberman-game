"""
Settings Menu
Game settings and configuration interface
"""

import pygame
from typing import Optional, Callable
from config.game_config import GameConfig
from config.colors import Colors
from ui.menu import Menu, Button, Slider, Toggle


class SettingsMenu(Menu):
    """Game settings menu"""
    
    def __init__(self):
        super().__init__("SETTINGS", 450, 540)
        self.sliders = []
        self.toggles = []
        
        # Create settings controls
        self._create_settings_controls()
        
        # Add menu buttons
        apply_btn = self.add_button("Apply", self._apply_settings)
        reset_btn = self.add_button("Reset to Defaults", self._reset_settings)
        back_btn = self.add_button("Back", self._back)
        
        # Reposition buttons horizontally at the bottom to avoid overlap
        btn_y = self.rect.bottom - 60
        btn_w_normal = 110
        btn_w_wide = 160
        
        apply_btn.rect = pygame.Rect(self.rect.centerx - 190, btn_y, btn_w_normal, 40)
        reset_btn.rect = pygame.Rect(self.rect.centerx - 70, btn_y, btn_w_wide, 40)
        back_btn.rect = pygame.Rect(self.rect.centerx + 100, btn_y, btn_w_normal, 40)
    
    def _create_settings_controls(self):
        """Create settings controls"""
        x = self.rect.x + 50
        y = self.rect.y + 80
        
        # Graphics settings (increased width to 350 for premium feel)
        self.fps_slider = Slider(x, y, 350, 15, 30, 120, GameConfig.FPS, "FPS")
        self.sliders.append(self.fps_slider)
        
        # Audio settings (will be connected to audio manager)
        self.master_volume_slider = Slider(x, y + 60, 350, 15, 0, 1, 0.7, "Master Volume")
        self.sliders.append(self.master_volume_slider)
        
        self.music_volume_slider = Slider(x, y + 120, 350, 15, 0, 1, 0.4, "Music Volume")
        self.sliders.append(self.music_volume_slider)
        
        self.sfx_volume_slider = Slider(x, y + 180, 350, 15, 0, 1, 0.6, "SFX Volume")
        self.sliders.append(self.sfx_volume_slider)
        
        # Audio toggles (aligned horizontally in a single row)
        self.audio_enabled_toggle = Toggle(self.rect.x + 80, self.rect.y + 350, 60, 20, "Audio", True)
        self.toggles.append(self.audio_enabled_toggle)
        
        self.mute_toggle = Toggle(self.rect.x + 240, self.rect.y + 350, 60, 20, "Mute", False)
        self.toggles.append(self.mute_toggle)
    
    def update(self, mouse_pos: tuple, mouse_pressed: bool, dt_sec: float = 0.016, sound_manager=None):
        """Update settings menu"""
        super().update(mouse_pos, mouse_pressed, dt_sec, sound_manager)
        
        # Only update controls when visible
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
        """Draw the settings menu with scale transitions"""
        if not self.visible:
            return
            
        super().draw(surface)
        
        # Get current scaled coordinates
        t = self.transition_progress
        scale = 0.8 + 0.2 * t
        drawn_rect = pygame.Rect(
            self.rect.centerx - int(self.width * scale) // 2,
            self.rect.centery - int(self.height * scale) // 2,
            int(self.width * scale),
            int(self.height * scale)
        )
        
        # Draw scaled sliders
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
        
        # Draw scaled toggles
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
    
    def _apply_settings(self):
        """Apply settings"""
        # Update game config
        GameConfig.FPS = int(self.fps_slider.value)
        
        # Apply audio settings if audio manager is available
        if hasattr(self, 'sound_manager') and self.sound_manager:
            self.sound_manager.set_master_volume(self.master_volume_slider.value)
            self.sound_manager.set_music_volume(self.music_volume_slider.value)
            self.sound_manager.set_sfx_volume(self.sfx_volume_slider.value)
            
            # Apply mute state if toggled
            if self.mute_toggle.state != self.sound_manager.settings.mute:
                self.sound_manager.toggle_mute()
        
        self.hide()
        if hasattr(self, 'main_menu') and self.main_menu:
            self.main_menu.show()
    
    def _reset_settings(self):
        """Reset settings to defaults"""
        # Reset sliders
        self.fps_slider.set_value(60)
        self.master_volume_slider.set_value(0.7)
        self.music_volume_slider.set_value(0.4)
        self.sfx_volume_slider.set_value(0.6)
        
        # Reset toggles
        self.audio_enabled_toggle.set_state(True)
        self.mute_toggle.set_state(False)
    
    def _back(self):
        """Go back to main menu"""
        self.hide()
        if hasattr(self, 'main_menu') and self.main_menu:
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
    
    def set_main_menu(self, main_menu):
        """Set reference to main menu"""
        self.main_menu = main_menu


class VideoSettingsMenu(Menu):
    """Video settings menu"""
    
    def __init__(self):
        super().__init__("VIDEO SETTINGS", 400, 350)
        self.toggles = []
        
        # Create video controls
        self._create_video_controls()
        
        # Add menu buttons
        self.add_button("Apply", self._apply_settings)
        self.add_button("Back", self._back)
    
    def _create_video_controls(self):
        """Create video settings controls"""
        x = self.rect.x + 50
        y = self.rect.y + 80
        
        # Resolution settings
        self.resolution_slider = Slider(x, y, 200, 15, 0.5, 2.0, 1.0, "Resolution Scale")
        
        # Display settings
        self.fullscreen_toggle = Toggle(x, y + 60, 60, 20, "Fullscreen", False)
        self.toggles.append(self.fullscreen_toggle)
        
        self.vsync_toggle = Toggle(x + 150, y + 60, 60, 20, "VSync", True)
        self.toggles.append(self.vsync_toggle)
        
        # Visual effects
        self.particles_toggle = Toggle(x, y + 120, 60, 20, "Particles", True)
        self.toggles.append(self.particles_toggle)
        
        self.screen_shake_toggle = Toggle(x + 150, y + 120, 60, 20, "Screen Shake", True)
        self.toggles.append(self.screen_shake_toggle)
    
    def update(self, mouse_pos: tuple, mouse_pressed: bool, dt_sec: float = 0.016, sound_manager=None):
        """Update video settings menu"""
        super().update(mouse_pos, mouse_pressed, dt_sec, sound_manager)
        
        if not self.visible:
            return
            
        self.resolution_slider.update(mouse_pos, mouse_pressed, dt_sec)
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
        """Draw the video settings menu"""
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
        
        # Draw resolution slider scaled
        orig_offset_y = self.resolution_slider.rect.y - self.rect.y
        orig_offset_x = self.resolution_slider.rect.x - self.rect.x
        original_rect = self.resolution_slider.rect.copy()
        
        self.resolution_slider.rect.x = drawn_rect.x + int(orig_offset_x * scale)
        self.resolution_slider.rect.y = drawn_rect.y + int(orig_offset_y * scale)
        self.resolution_slider.rect.width = int(original_rect.width * scale)
        self.resolution_slider.rect.height = int(original_rect.height * scale)
        
        self.resolution_slider.draw(surface, self.font_medium)
        self.resolution_slider.rect = original_rect
        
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
    
    def _apply_settings(self):
        """Apply video settings"""
        # Apply resolution scale
        scale = self.resolution_slider.value
        new_width = int(800 * scale)
        new_height = int(600 * scale)
        
        self.hide()
        if hasattr(self, 'settings_menu') and self.settings_menu:
            self.settings_menu.show()
    
    def _back(self):
        """Go back to settings menu"""
        self.hide()
        if hasattr(self, 'settings_menu') and self.settings_menu:
            self.settings_menu.show()
    
    def set_settings_menu(self, settings_menu):
        """Set reference to settings menu"""
        self.settings_menu = settings_menu
