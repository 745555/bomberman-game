"""
Main Menu and UI Components
Enhanced with premium graphics, smooth animations, scrolling grids, and particles.
"""

import pygame
import random
import math
from typing import List, Tuple, Optional, Callable
from config.game_config import GameConfig
from config.colors import Colors
from game.core.game_state import GameState


class Button:
    """Interactive button with smooth hover animations and sound triggers"""
    
    def __init__(self, x: int, y: int, width: int, height: int, 
                 text: str, callback: Callable):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.callback = callback
        self.hovered = False
        self.pressed = False
        self.enabled = True
        self.hover_progress = 0.0
        self.prev_hovered = False
        
    def update(self, mouse_pos: Tuple[int, int], mouse_pressed: bool, dt_sec: float = 0.016, sound_manager=None):
        """Update button state and animate hover effect"""
        if not self.enabled:
            self.hovered = False
            self.pressed = False
            self.hover_progress = 0.0
            return
            
        self.hovered = self.rect.collidepoint(mouse_pos)
        self.pressed = self.hovered and mouse_pressed
        
        # Trigger hover sound
        if self.hovered and not self.prev_hovered:
            if sound_manager:
                sound_manager.play_sound('menu_hover')
        self.prev_hovered = self.hovered
        
        # Interpolate hover progress (smooth transition)
        target_hover = 1.0 if self.hovered else 0.0
        self.hover_progress += (target_hover - self.hover_progress) * 15.0 * dt_sec
        self.hover_progress = max(0.0, min(1.0, self.hover_progress))
        
    def handle_click(self, mouse_pos: Tuple[int, int], sound_manager=None) -> bool:
        """Handle button click and play select sound"""
        if self.enabled and self.rect.collidepoint(mouse_pos):
            if sound_manager:
                sound_manager.play_sound('menu_select')
            self.callback()
            return True
        return False
        
    def draw(self, surface, font: pygame.font.Font, selected: bool = False):
        """Draw button with gradients, expansion, and text offsets"""
        # Blend button colors based on hover progress
        normal_bg = (32, 42, 60)
        
        # Hover color selection based on button text (aesthetic design)
        if "Quit" in self.text or "No" in self.text:
            hover_bg = (220, 60, 60)       # Vivid Red
        elif "Start" in self.text or "Yes" in self.text or "Resume" in self.text:
            hover_bg = (50, 190, 80)       # Glowing green
        else:
            hover_bg = (60, 150, 240)      # Cyber Blue
            
        color = Colors.blend_colors(normal_bg, hover_bg, self.hover_progress)
        
        # Apply selection highlight if needed
        if selected:
            color = Colors.blend_colors(color, (255, 255, 255), 0.15)
            
        # Smoothly expand button size on hover/selection
        effective_hover = max(self.hover_progress, 0.7 if selected else 0.0)
        expand = int(effective_hover * 3)
        drawn_rect = self.rect.inflate(expand * 2, expand * 2)
        
        # Click compression (tactile feedback)
        if self.pressed:
            drawn_rect = drawn_rect.inflate(-4, -4)
            
        # Draw background panel
        pygame.draw.rect(surface, color, drawn_rect, border_radius=6)
        
        # Draw glowing borders
        border_col = Colors.blend_colors((75, 95, 125), (255, 255, 255), effective_hover)
        pygame.draw.rect(surface, border_col, drawn_rect, 2, border_radius=6)
        
        # Draw neon line on hover for extra depth
        if effective_hover > 0.05:
            highlight_rect = pygame.Rect(
                drawn_rect.x + 2, drawn_rect.y + 2,
                drawn_rect.width - 4, 2
            )
            pygame.draw.rect(surface, (255, 255, 255, int(100 * effective_hover)), highlight_rect, border_radius=1)
            
        # Text styling
        text_color = (130, 140, 155) if not self.enabled else Colors.blend_colors((220, 220, 230), (255, 255, 255), effective_hover)
        text_surface = font.render(self.text, True, text_color)
        
        # Shift text slightly down if pressed
        text_rect = text_surface.get_rect(center=drawn_rect.center)
        if self.pressed:
            text_rect.y += 1
            
        surface.blit(text_surface, text_rect)
        
    def set_enabled(self, enabled: bool):
        """Set button enabled state"""
        self.enabled = enabled


class Slider:
    """Interactive slider with smooth hover transitions"""
    
    def __init__(self, x: int, y: int, width: int, height: int,
                 min_val: float, max_val: float, initial_val: float,
                 label: str, callback: Callable = None):
        self.rect = pygame.Rect(x, y, width, height)
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        self.label = label
        self.callback = callback
        self.dragging = False
        self.enabled = True
        self.hover_progress = 0.0
        self.hovered = False
        
    def update(self, mouse_pos: tuple, mouse_pressed: bool, dt_sec: float = 0.016):
        """Update slider state with smooth hover interpolation"""
        if not self.enabled:
            self.dragging = False
            self.hover_progress = 0.0
            return
            
        self.hovered = self.rect.inflate(0, 10).collidepoint(mouse_pos)
        
        if mouse_pressed and self.hovered:
            self.dragging = True
        elif not mouse_pressed:
            self.dragging = False
            
        if self.dragging:
            relative_x = mouse_pos[0] - self.rect.x
            relative_x = max(0, min(self.rect.width, relative_x))
            self.value = self.min_val + (relative_x / self.rect.width) * (self.max_val - self.min_val)
            
            if self.callback:
                self.callback(self.value)
                
        # Hover animation
        target_hover = 1.0 if (self.hovered or self.dragging) else 0.0
        self.hover_progress += (target_hover - self.hover_progress) * 12.0 * dt_sec
        self.hover_progress = max(0.0, min(1.0, self.hover_progress))
        
    def draw(self, surface, font: pygame.font.Font):
        """Draw slider with smooth highlights and custom look"""
        label_text = f"{self.label}: {self.value:.2f}"
        label_color = Colors.blend_colors(Colors.TEXT_LIGHT, (255, 255, 255), self.hover_progress)
        label_surface = font.render(label_text, True, label_color)
        surface.blit(label_surface, (self.rect.x, self.rect.y - 20))
        
        # Track thickness pulse
        bg_color = Colors.UI_SLIDER_BG if self.enabled else (50, 50, 50)
        track_h = int(self.rect.height + self.hover_progress * 2)
        track_rect = pygame.Rect(self.rect.x, self.rect.y + (self.rect.height - track_h) // 2, self.rect.width, track_h)
        pygame.draw.rect(surface, bg_color, track_rect, border_radius=4)
        
        # Filled portion
        fill_width = int((self.value - self.min_val) / (self.max_val - self.min_val) * self.rect.width)
        fill_rect = pygame.Rect(self.rect.x, track_rect.y, fill_width, track_h)
        fill_color = Colors.UI_SLIDER_FILL if self.enabled else (70, 70, 70)
        if self.enabled and self.hover_progress > 0:
            fill_color = Colors.blend_colors(fill_color, (150, 255, 150), self.hover_progress * 0.3)
        pygame.draw.rect(surface, fill_color, fill_rect, border_radius=4)
        
        # Border
        border_col = Colors.blend_colors(Colors.UI_SLIDER_BORDER, (200, 200, 200), self.hover_progress)
        pygame.draw.rect(surface, border_col, track_rect, 1, border_radius=4)
        
        # Handle
        handle_x = self.rect.x + fill_width
        handle_w = int(10 + self.hover_progress * 4)
        handle_h = int(self.rect.height + 6 + self.hover_progress * 4)
        handle_rect = pygame.Rect(handle_x - handle_w // 2, self.rect.y + (self.rect.height - handle_h) // 2, handle_w, handle_h)
        handle_color = (255, 255, 255) if self.enabled else (100, 100, 100)
        pygame.draw.rect(surface, handle_color, handle_rect, border_radius=3)
        if self.enabled:
            pygame.draw.line(surface, (150, 150, 150), (handle_x, handle_rect.top + 3), (handle_x, handle_rect.bottom - 3), 1)

    def set_value(self, value: float):
        """Set slider value"""
        self.value = max(self.min_val, min(self.max_val, value))
    
    def set_enabled(self, enabled: bool):
        """Set slider enabled state"""
        self.enabled = enabled


class Toggle:
    """Interactive toggle switch with smooth animations"""
    
    def __init__(self, x: int, y: int, width: int, height: int,
                 label: str, initial_state: bool, callback: Callable = None):
        self.rect = pygame.Rect(x, y, width, height)
        self.label = label
        self.state = initial_state
        self.callback = callback
        self.enabled = True
        self.hovered = False
        self.hover_progress = 0.0
        self.slide_progress = 1.0 if initial_state else 0.0
        
    def update(self, mouse_pos: tuple, dt_sec: float = 0.016):
        """Update toggle states & animations"""
        if not self.enabled:
            self.hovered = False
            return
            
        self.hovered = self.rect.collidepoint(mouse_pos)
        
        # Hover animation
        target_hover = 1.0 if self.hovered else 0.0
        self.hover_progress += (target_hover - self.hover_progress) * 12.0 * dt_sec
        self.hover_progress = max(0.0, min(1.0, self.hover_progress))
        
        # Switch sliding animation
        target_slide = 1.0 if self.state else 0.0
        self.slide_progress += (target_slide - self.slide_progress) * 15.0 * dt_sec
        self.slide_progress = max(0.0, min(1.0, self.slide_progress))
        
    def handle_click(self, mouse_pos: tuple, sound_manager=None) -> bool:
        """Handle mouse click and toggle state"""
        if not self.enabled:
            return False
        
        if self.rect.collidepoint(mouse_pos):
            self.state = not self.state
            if sound_manager:
                sound_manager.play_sound('menu_select')
            if self.callback:
                self.callback(self.state)
            return True
        return False
        
    def draw(self, surface, font: pygame.font.Font):
        """Draw toggle with glowing colors and sliding button"""
        # Draw label
        label_text = f"{self.label}: {'ON' if self.state else 'OFF'}"
        label_color = Colors.blend_colors(Colors.TEXT_LIGHT, (255, 255, 255), self.hover_progress)
        label_surface = font.render(label_text, True, label_color)
        surface.blit(label_surface, (self.rect.x, self.rect.y - 20))
        
        # Draw toggle background
        off_color = (60, 60, 65)
        on_color = (50, 180, 80)
        bg_color = Colors.blend_colors(off_color, on_color, self.slide_progress)
        if not self.enabled:
            bg_color = (100, 100, 100)
            
        pygame.draw.rect(surface, bg_color, self.rect, border_radius=10)
        
        # Draw border
        border_col = Colors.blend_colors((140, 140, 145), (255, 255, 255), self.hover_progress)
        pygame.draw.rect(surface, border_col, self.rect, 2, border_radius=10)
        
        # Draw toggle handle sliding smoothly
        handle_w = self.rect.height - 6
        min_x = self.rect.x + 3
        max_x = self.rect.x + self.rect.width - handle_w - 3
        handle_x = int(min_x + (max_x - min_x) * self.slide_progress)
        
        handle_rect = pygame.Rect(handle_x, self.rect.y + 3, handle_w, handle_w)
        handle_color = (255, 255, 255)
        pygame.draw.rect(surface, handle_color, handle_rect, border_radius=6)

    def set_state(self, state: bool):
        """Set toggle state"""
        self.state = state
        self.slide_progress = 1.0 if state else 0.0
    
    def set_enabled(self, enabled: bool):
        """Set toggle enabled state"""
        self.enabled = enabled


class Menu:
    """Base menu class with scale transition entry"""
    
    def __init__(self, title: str, width: int = 400, height: int = 300):
        self.title = title
        self.width = width
        self.height = height
        self.buttons: List[Button] = []
        self.visible = False
        self.selected_option = 0
        self.transition_progress = 0.0
        
        # Font setup (Premium font choice)
        self.font_large = pygame.font.SysFont("segoe ui", 16)
        self.font_medium = pygame.font.SysFont("segoe ui", 14)
        self.font_small = pygame.font.SysFont("segoe ui", 12)
        
        # Center menu on screen
        self.rect = pygame.Rect(
            (GameConfig.SCREEN_W - width) // 2,
            (GameConfig.SCREEN_H - height) // 2,
            width,
            height
        )
    
    def add_button(self, text: str, callback: Callable) -> Button:
        """Add a button to the menu"""
        button_y = self.rect.top + 95 + len(self.buttons) * 50
        button_x = self.rect.centerx - GameConfig.BUTTON_WIDTH // 2
        
        button = Button(
            button_x, button_y,
            GameConfig.BUTTON_WIDTH, GameConfig.BUTTON_HEIGHT,
            text, callback
        )
        self.buttons.append(button)
        return button
    
    def update(self, mouse_pos: Tuple[int, int], mouse_pressed: bool, dt_sec: float = 0.016, sound_manager=None):
        """Update menu state and transitions"""
        if not self.visible:
            return
            
        # Update transition
        self.transition_progress += (1.0 - self.transition_progress) * 12.0 * dt_sec
        self.transition_progress = min(1.0, self.transition_progress)
        
        # Update buttons
        for button in self.buttons:
            button.update(mouse_pos, mouse_pressed, dt_sec, sound_manager)
    
    def handle_click(self, mouse_pos: Tuple[int, int], sound_manager=None) -> bool:
        """Handle mouse click (only when transition is mostly done)"""
        if not self.visible or self.transition_progress < 0.95:
            return False
        
        for button in self.buttons:
            if button.handle_click(mouse_pos, sound_manager):
                return True
        return False
    
    def draw(self, surface):
        """Draw the menu with zoom transition and glassmorphism styling"""
        if not self.visible:
            return
        
        # Draw screen overlay if this is a pause menu or confirmation dialog
        is_paused = (self.title == "PAUSED" or self.title == "CONFIRM")
        if is_paused:
            overlay = pygame.Surface((GameConfig.SCREEN_W, GameConfig.SCREEN_H))
            overlay.set_alpha(150)
            overlay.fill((0, 0, 0))
            surface.blit(overlay, (0, 0))
            
        # Scale container
        t = self.transition_progress
        scale = 0.8 + 0.2 * t
        
        w = int(self.width * scale)
        h = int(self.height * scale)
        x = self.rect.centerx - w // 2
        y = self.rect.centery - h // 2
        drawn_rect = pygame.Rect(x, y, w, h)
        
        # Shadow
        shadow_rect = drawn_rect.copy()
        shadow_rect.x += 6
        shadow_rect.y += 6
        pygame.draw.rect(surface, (8, 12, 20), shadow_rect, border_radius=12)
        
        # Glassmorphic background
        pygame.draw.rect(surface, (20, 28, 42), drawn_rect, border_radius=12)
        
        # Pulsing glowing border
        pulse = math.sin(pygame.time.get_ticks() * 0.003) * 0.15 + 0.85
        border_col = Colors.blend_colors((60, 80, 110), (120, 150, 200), pulse * self.transition_progress)
        pygame.draw.rect(surface, border_col, drawn_rect, 3, border_radius=12)
        
        # Title styling
        title_bounce = math.sin(pygame.time.get_ticks() * 0.003) * 3.0
        
        if self.title == "BOMBERMAN LEGENDARY":
            pass  # MainMenu draws its own simple panel
        else:
            title_font = pygame.font.SysFont("impact", 26)
            title_surface = title_font.render(self.title, True, (255, 255, 255))
            title_rect = title_surface.get_rect(center=(drawn_rect.centerx, drawn_rect.top + 30))
            
            glow_col = (255, 100, 30) if self.title in ("PAUSED", "CONFIRM") else (60, 150, 255)
            for dx, dy in [(-1, -1), (1, -1), (-1, 1), (1, 1)]:
                glow_surf = title_font.render(self.title, True, glow_col)
                surface.blit(glow_surf, (title_rect.x + dx, title_rect.y + dy + int(title_bounce)))
            surface.blit(title_surface, (title_rect.x, title_rect.y + int(title_bounce)))
            
        # Draw scaled buttons
        for i, button in enumerate(self.buttons):
            orig_offset_y = button.rect.y - self.rect.y
            orig_offset_x = button.rect.x - self.rect.x
            
            original_button_rect = button.rect.copy()
            
            button.rect.x = drawn_rect.x + int(orig_offset_x * scale)
            button.rect.y = drawn_rect.y + int(orig_offset_y * scale)
            button.rect.width = int(original_button_rect.width * scale)
            button.rect.height = int(original_button_rect.height * scale)
            
            button.draw(surface, self.font_medium, i == self.selected_option)
            
            button.rect = original_button_rect
    
    def handle_key(self, key: int, sound_manager=None):
        """Handle keyboard navigation and selection with sound effects"""
        if not self.visible or not self.buttons or self.transition_progress < 0.95:
            return
        
        if key == pygame.K_UP:
            self.selected_option = (self.selected_option - 1) % len(self.buttons)
            if sound_manager:
                sound_manager.play_sound('menu_hover')
        elif key == pygame.K_DOWN:
            self.selected_option = (self.selected_option + 1) % len(self.buttons)
            if sound_manager:
                sound_manager.play_sound('menu_hover')
        elif key == pygame.K_RETURN or key == pygame.K_KP_ENTER:
            if self.selected_option < len(self.buttons):
                if sound_manager:
                    sound_manager.play_sound('menu_select')
                self.buttons[self.selected_option].callback()
    
    def show(self):
        """Show the menu and reset transition progress"""
        self.visible = True
        self.selected_option = 0
        self.transition_progress = 0.0
    
    def hide(self):
        """Hide the menu"""
        self.visible = False
        self.transition_progress = 0.0
    
    def is_visible(self) -> bool:
        """Check if menu is visible"""
        return self.visible


class MainMenu(Menu):
    """Simple main game menu"""

    def __init__(self):
        super().__init__("BOMBERMAN LEGENDARY", 360, 300)
        self.menu_manager = None

        self.add_button("Start Game", self._start_game)
        self.add_button("Settings", self._open_settings)
        self.add_button("Audio Controls", self._open_audio)
        self.add_button("Quit", self._quit_game)

    def show(self):
        super().show()
        self.transition_progress = 1.0

    def handle_click(self, mouse_pos: Tuple[int, int], sound_manager=None) -> bool:
        if not self.visible:
            return False
        for button in self.buttons:
            if button.handle_click(mouse_pos, sound_manager):
                return True
        return False

    def draw(self, surface):
        """Plain centered menu — no animations or decorative effects."""
        if not self.visible:
            return

        panel = self.rect
        pygame.draw.rect(surface, (30, 38, 52), panel, border_radius=6)
        pygame.draw.rect(surface, (90, 105, 130), panel, 2, border_radius=6)

        title_font = pygame.font.SysFont("segoe ui", 26, bold=True)
        title_surface = title_font.render("Bomberman", True, Colors.TEXT_LIGHT)
        surface.blit(title_surface, title_surface.get_rect(center=(panel.centerx, panel.top + 42)))

        sub_font = pygame.font.SysFont("segoe ui", 13)
        sub_surface = sub_font.render("Legendary", True, (170, 180, 200))
        surface.blit(sub_surface, sub_surface.get_rect(center=(panel.centerx, panel.top + 72)))

        for i, button in enumerate(self.buttons):
            button.draw(surface, self.font_medium, i == self.selected_option)

    def handle_key(self, key: int, sound_manager=None):
        """Keyboard navigation for the main menu."""
        if not self.visible or not self.buttons:
            return
        if key == pygame.K_ESCAPE:
            self._quit_game()
            return
        if key == pygame.K_UP:
            self.selected_option = (self.selected_option - 1) % len(self.buttons)
            if sound_manager:
                sound_manager.play_sound('menu_hover')
        elif key == pygame.K_DOWN:
            self.selected_option = (self.selected_option + 1) % len(self.buttons)
            if sound_manager:
                sound_manager.play_sound('menu_hover')
        elif key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            if sound_manager:
                sound_manager.play_sound('menu_select')
            self.buttons[self.selected_option].callback()

    def _start_game(self):
        """Start the game"""
        self.hide()
        if hasattr(self, 'game_engine'):
            self.game_engine.reset_game()
    
    def _open_settings(self):
        """Open settings menu"""
        self.hide()
        if hasattr(self, 'settings_menu'):
            self.settings_menu.show()
    
    def _open_audio(self):
        """Open audio controls"""
        self.hide()
        if hasattr(self, 'audio_menu'):
            self.audio_menu.show()
    
    def _quit_game(self):
        """Quit the game and close the application window."""
        if hasattr(self, 'game_engine') and self.game_engine:
            self.game_engine.running = False
        if self.menu_manager and self.menu_manager.app:
            self.menu_manager.app.running = False

    def set_game_engine(self, game_engine):
        """Set reference to game engine"""
        self.game_engine = game_engine
    
    def set_menus(self, settings_menu, audio_menu):
        """Set references to other menus"""
        self.settings_menu = settings_menu
        self.audio_menu = audio_menu


class PauseMenu(Menu):
    """Pause menu"""
    
    def __init__(self):
        super().__init__("PAUSED", 300, 260)
        
        # Add pause menu buttons
        self.add_button("Resume", self._resume_game)
        self.add_button("Settings", self._open_settings)
        self.add_button("Main Menu", self._main_menu)
    
    def _resume_game(self):
        """Resume the game"""
        self.hide()
        if hasattr(self, 'game_engine'):
            self.game_engine.state = GameState.PLAYING
    
    def _open_settings(self):
        """Open settings menu"""
        self.hide()
        if hasattr(self, 'settings_menu'):
            self.settings_menu.show()
    
    def _main_menu(self):
        """Return to main menu"""
        self.hide()
        if hasattr(self, 'main_menu'):
            self.main_menu.show()
    
    def set_game_engine(self, game_engine):
        """Set reference to game engine"""
        self.game_engine = game_engine
    
    def set_menus(self, settings_menu, main_menu):
        """Set references to other menus"""
        self.settings_menu = settings_menu
        self.main_menu = main_menu


class ConfirmationDialog(Menu):
    """Confirmation dialog for important actions"""
    
    def __init__(self, message: str, confirm_callback: Callable, cancel_callback: Callable = None):
        super().__init__("CONFIRM", 350, 220)
        self.message = message
        self.confirm_callback = confirm_callback
        self.cancel_callback = cancel_callback
        
        # Add dialog buttons
        self.add_button("Yes", self._confirm)
        self.add_button("No", self._cancel)
    
    def _confirm(self):
        """Confirm action"""
        self.hide()
        if self.confirm_callback:
            self.confirm_callback()
    
    def _cancel(self):
        """Cancel action"""
        self.hide()
        if self.cancel_callback:
            self.cancel_callback()
    
    def draw(self, surface):
        """Draw the confirmation dialog with transition scale"""
        if not self.visible:
            return
            
        # Draw background dark overlay
        overlay = pygame.Surface((GameConfig.SCREEN_W, GameConfig.SCREEN_H))
        overlay.set_alpha(150)
        overlay.fill((0, 0, 0))
        surface.blit(overlay, (0, 0))
        
        # Compute transition scale
        t = self.transition_progress
        scale = 0.8 + 0.2 * t
        
        w = int(self.width * scale)
        h = int(self.height * scale)
        x = self.rect.centerx - w // 2
        y = self.rect.centery - h // 2
        drawn_rect = pygame.Rect(x, y, w, h)
        
        # Shadow
        shadow_rect = drawn_rect.copy()
        shadow_rect.x += 6
        shadow_rect.y += 6
        pygame.draw.rect(surface, (8, 12, 20), shadow_rect, border_radius=12)
        
        # Dialog background
        pygame.draw.rect(surface, (20, 28, 42), drawn_rect, border_radius=12)
        pygame.draw.rect(surface, Colors.TEXT_WARNING, drawn_rect, 3, border_radius=12)
        
        # Title
        title_font = pygame.font.SysFont("impact", 26)
        title_surface = title_font.render(self.title, True, Colors.TEXT_WARNING)
        title_rect = title_surface.get_rect(center=(drawn_rect.centerx, drawn_rect.top + 30))
        surface.blit(title_surface, title_rect)
        
        # Draw message relative to transition scale
        message_lines = self.message.split('\n')
        y_offset = drawn_rect.top + int(65 * scale)
        for line in message_lines:
            message_surface = self.font_medium.render(line, True, Colors.TEXT_LIGHT)
            message_rect = message_surface.get_rect(center=(drawn_rect.centerx, y_offset))
            surface.blit(message_surface, message_rect)
            y_offset += int(25 * scale)
            
        # Draw buttons
        for i, button in enumerate(self.buttons):
            orig_offset_y = button.rect.y - self.rect.y
            orig_offset_x = button.rect.x - self.rect.x
            
            original_button_rect = button.rect.copy()
            
            button.rect.x = drawn_rect.x + int(orig_offset_x * scale)
            button.rect.y = drawn_rect.y + int(orig_offset_y * scale)
            button.rect.width = int(original_button_rect.width * scale)
            button.rect.height = int(original_button_rect.height * scale)
            
            button.draw(surface, self.font_medium, i == self.selected_option)
            
            button.rect = original_button_rect


class ScrollingGrid:
    """Sleek retro-style scrolling background grid"""
    
    def __init__(self, screen_w: int, screen_h: int):
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.scroll_y = 0.0
        self.speed = 35.0  # Pixels per second
        self.grid_size = 60
        
    def update(self, dt_sec: float):
        self.scroll_y = (self.scroll_y + self.speed * dt_sec) % self.grid_size
        
    def draw(self, surface):
        grid_color = (25, 30, 48)
        
        # Vertical lines
        for x in range(0, self.screen_w + self.grid_size, self.grid_size):
            pygame.draw.line(surface, grid_color, (x, 0), (x, self.screen_h), 1)
            
        # Horizontal lines
        offset_y = int(self.scroll_y)
        for y in range(-self.grid_size + offset_y, self.screen_h + self.grid_size, self.grid_size):
            pygame.draw.line(surface, grid_color, (0, y), (self.screen_w, y), 1)


class MenuManager:
    """Manages all menus in the game with background effects"""
    
    def __init__(self, game_engine):
        self.game_engine = game_engine
        self.app = None
        self.main_menu = MainMenu()
        self.pause_menu = PauseMenu()
        self.settings_menu = None
        self.audio_menu = None
        self.active_dialog: Optional[ConfirmationDialog] = None

        self.grid = ScrollingGrid(GameConfig.SCREEN_W, GameConfig.SCREEN_H)

        self.main_menu.set_game_engine(game_engine)
        self.main_menu.menu_manager = self
        self.pause_menu.set_game_engine(game_engine)

        self.main_menu.show()

    def set_application(self, app):
        """Link to BombermanGame so Quit can stop the main loop."""
        self.app = app
    
    def update(self, mouse_pos: Tuple[int, int], mouse_pressed: bool, dt: float = 16.6):
        """Update background animations and menus"""
        dt_sec = dt / 1000.0
        sm = self.game_engine.sound_manager if self.game_engine else None
        
        if not self.pause_menu.visible and not self.main_menu.visible:
            self.grid.update(dt_sec)

        self.main_menu.update(mouse_pos, mouse_pressed, dt_sec, sm)
        self.pause_menu.update(mouse_pos, mouse_pressed, dt_sec, sm)
        if self.settings_menu:
            self.settings_menu.update(mouse_pos, mouse_pressed, dt_sec, sm)
        if self.audio_menu:
            self.audio_menu.update(mouse_pos, mouse_pressed, dt_sec, sm)
        
        if self.active_dialog:
            self.active_dialog.update(mouse_pos, mouse_pressed, dt_sec, sm)
    
    def handle_click(self, mouse_pos: Tuple[int, int]):
        """Handle mouse clicks with audio cues"""
        sm = self.game_engine.sound_manager if self.game_engine else None
        
        if self.active_dialog and self.active_dialog.visible:
            self.active_dialog.handle_click(mouse_pos, sm)
        elif self.pause_menu.visible:
            self.pause_menu.handle_click(mouse_pos, sm)
        elif self.main_menu.visible:
            self.main_menu.handle_click(mouse_pos, sm)
        elif self.settings_menu and self.settings_menu.visible:
            self.settings_menu.handle_click(mouse_pos, sm)
        elif self.audio_menu and self.audio_menu.visible:
            self.audio_menu.handle_click(mouse_pos, sm)
    
    def handle_key(self, key: int):
        """Handle keyboard input with audio cues"""
        sm = self.game_engine.sound_manager if self.game_engine else None
        
        if self.active_dialog and self.active_dialog.visible:
            pass
        elif self.pause_menu.visible:
            if key == pygame.K_ESCAPE:
                self.hide_pause_menu()
            else:
                self.pause_menu.handle_key(key, sm)
        elif self.main_menu.visible:
            self.main_menu.handle_key(key, sm)
        elif self.settings_menu and self.settings_menu.visible:
            if key == pygame.K_ESCAPE:
                self.settings_menu._back()
            else:
                self.settings_menu.handle_key(key, sm)
        elif self.audio_menu and self.audio_menu.visible:
            if key == pygame.K_ESCAPE:
                self.audio_menu._back()
            else:
                self.audio_menu.handle_key(key, sm)
        else:
            # In-game keys
            if key == pygame.K_ESCAPE:
                self.show_pause_menu()
    
    def draw(self, surface):
        """Draw all menus and background effects"""
        if not self.pause_menu.visible:
            surface.fill(Colors.BG)
            if not self.main_menu.visible:
                self.grid.draw(surface)

        # Draw menus
        self.main_menu.draw(surface)
        self.pause_menu.draw(surface)
        if self.settings_menu:
            self.settings_menu.draw(surface)
        if self.audio_menu:
            self.audio_menu.draw(surface)
        
        if self.active_dialog:
            self.active_dialog.draw(surface)
    
    def show_main_menu(self):
        """Show main menu"""
        self.main_menu.show()
        self.pause_menu.hide()
        if self.settings_menu:
            self.settings_menu.hide()
        if self.audio_menu:
            self.audio_menu.hide()
    
    def show_pause_menu(self):
        """Show pause menu"""
        if self.game_engine.state == GameState.PLAYING:
            self.game_engine.state = GameState.PAUSED
            self.pause_menu.show()
    
    def hide_pause_menu(self):
        """Hide pause menu"""
        self.pause_menu.hide()
        if self.game_engine.state == GameState.PAUSED:
            self.game_engine.state = GameState.PLAYING
    
    def show_confirmation(self, message: str, confirm_callback: Callable, 
                          cancel_callback: Callable = None):
        """Show confirmation dialog"""
        self.active_dialog = ConfirmationDialog(message, confirm_callback, cancel_callback)
        self.active_dialog.show()
    
    def is_menu_active(self) -> bool:
        """Check if any menu is active"""
        return (self.main_menu.visible or 
                self.pause_menu.visible or 
                (self.settings_menu and self.settings_menu.visible) or
                (self.audio_menu and self.audio_menu.visible) or
                (self.active_dialog and self.active_dialog.visible))
