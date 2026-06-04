"""
Bomberman Legendary - Main Entry Point
A modern, feature-rich Bomberman game with advanced audio system
"""

import sys
import os
import pygame
from typing import Optional

# Add the project root to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config.game_config import GameConfig
from config.colors import Colors
from audio.sound_manager import SoundManager
from game.core.game_engine import GameEngine
from game.core.game_state import GameState
from ui.menu import MenuManager
from utils.logger import Logger
from utils.performance import performance_monitor


class BombermanGame:
    """Main game class"""
    
    def __init__(self):
        self.logger = Logger("BombermanGame")
        self.sound_manager: Optional[SoundManager] = None
        self.game_engine: Optional[GameEngine] = None
        self.menu_manager: Optional[MenuManager] = None
        self.running = True
        self.clock = None
        
        # Initialize game
        self._initialize_game()
    
    def _initialize_game(self):
        """Initialize game components"""
        try:
            # Initialize pygame
            pygame.init()
            pygame.mixer.init(frequency=48000, size=16, channels=2)
            
            # Fit window to monitor (taskbar + title bar) then show scaled if needed
            GameConfig.fit_to_display()
            window_size = (GameConfig.SCREEN_W, GameConfig.SCREEN_H)
            self.screen = pygame.display.set_mode(window_size, pygame.SCALED)
            pygame.display.set_caption("Bomberman Legendary")
            self.logger.info(
                f"Display: {window_size[0]}x{window_size[1]} "
                f"(tile {GameConfig.TILE_SIZE}px, scaled to fit screen)"
            )
            
            # Set up clock
            self.clock = pygame.time.Clock()
            
            # Initialize sound manager
            self.sound_manager = SoundManager("config/audio_config.json")
            
            # Initialize game engine
            self.game_engine = GameEngine(self.sound_manager)
            
            # Initialize menu manager
            self.menu_manager = MenuManager(self.game_engine)
            self.menu_manager.set_application(self)

            # Set up menu references
            self._setup_menu_references()
            
            self.logger.info("Bomberman Legendary initialized successfully")
            
        except Exception as e:
            self.logger.critical(f"Failed to initialize game: {e}")
            self._cleanup()
            sys.exit(1)
    
    def _setup_menu_references(self):
        """Set up cross-references between menus"""
        if not self.menu_manager:
            return
        
        # Set up sound manager references
        from ui.settings_menu import SettingsMenu
        from ui.audio_controls import AudioControlsMenu
        
        # Create additional menus
        settings_menu = SettingsMenu()
        audio_menu = AudioControlsMenu()
        
        # Set up references
        settings_menu.set_sound_manager(self.sound_manager)
        settings_menu.set_main_menu(self.menu_manager.main_menu)
        
        audio_menu.set_sound_manager(self.sound_manager)
        audio_menu.set_main_menu(self.menu_manager.main_menu)
        
        # Link menus
        self.menu_manager.main_menu.set_menus(settings_menu, audio_menu)
        self.menu_manager.pause_menu.set_menus(settings_menu, self.menu_manager.main_menu)
        
        # Store references on MenuManager
        self.menu_manager.settings_menu = settings_menu
        self.menu_manager.audio_menu = audio_menu
        
        # Store references
        self.settings_menu = settings_menu
        self.audio_menu = audio_menu
    
    def handle_events(self) -> bool:
        """Handle all game events"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            elif event.type == pygame.KEYDOWN:
                # Handle menu navigation
                if self.menu_manager.is_menu_active():
                    self.menu_manager.handle_key(event.key)
                else:
                    # In-game keys are handled by game engine
                    if self.game_engine:
                        self.game_engine.event_handler._handle_key_down(event.key)
            
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1:  # Left click
                    mouse_pos = pygame.mouse.get_pos()
                    self.menu_manager.handle_click(mouse_pos)
        
        return True
    
    def update(self, dt: float):
        """Update game state"""
        # Update performance monitor
        performance_monitor.start_frame()
        
        # Update menus if active
        if self.menu_manager.is_menu_active():
            mouse_pos = pygame.mouse.get_pos()
            mouse_pressed = pygame.mouse.get_pressed()[0]
            self.menu_manager.update(mouse_pos, mouse_pressed, dt)
        else:
            if self.game_engine:
                self.game_engine.update(dt)
                if self.game_engine.should_return_to_menu():
                    self.menu_manager.show_main_menu()
                    self.game_engine.clear_victory_celebration()
        
        # End frame monitoring
        performance_monitor.end_frame()
    
    def draw(self):
        """Draw everything"""
        # Clear screen
        self.screen.fill(Colors.BG)
        
        # Draw game or menus
        if self.menu_manager.is_menu_active():
            # Draw game in background if paused
            if self.game_engine and self.menu_manager.pause_menu.visible:
                self.game_engine.draw()
            
            # Draw menus
            self.menu_manager.draw(self.screen)
        else:
            # Draw game
            if self.game_engine:
                self.game_engine.draw()
        
        # Update display
        pygame.display.flip()
    
    def run(self):
        """Main game loop"""
        self.logger.info("Starting Bomberman Legendary...")
        
        try:
            while self.running:
                # Calculate delta time
                dt = self.clock.tick(GameConfig.FPS)
                
                # Handle events
                if not self.handle_events():
                    break
                
                # Update
                self.update(dt)
                
                # Draw
                self.draw()
                
                # Update performance monitoring
                if performance_monitor.frame_count % 300 == 0:  # Every 5 seconds at 60 FPS
                    performance_monitor.record_memory_usage()
        
        except KeyboardInterrupt:
            self.logger.info("Game interrupted by user")
        except Exception as e:
            self.logger.error(f"Game error: {e}")
        finally:
            self._cleanup()
    
    def _cleanup(self):
        """Clean up resources"""
        self.logger.info("Cleaning up game resources...")
        
        if self.sound_manager:
            self.sound_manager.cleanup()
        
        if self.game_engine:
            self.game_engine.running = False
        
        pygame.quit()
        
        # Log performance report
        if performance_monitor.frame_count > 0:
            performance_monitor.log_performance_report()
        
        self.logger.info("Game cleanup complete")


def check_dependencies():
    """Check if all required dependencies are available"""
    missing_deps = []
    
    try:
        import pygame
    except ImportError:
        missing_deps.append("pygame")
    
    try:
        import numpy
    except ImportError:
        missing_deps.append("numpy")
    
    if missing_deps:
        print("Missing required dependencies:")
        for dep in missing_deps:
            print(f"  - {dep}")
        print("\nPlease install them using: pip install -r requirements.txt")
        return False
    
    return True


def main():
    """Main entry point"""
    print("=" * 60)
    print("BOMBERMAN LEGENDARY")
    print("=" * 60)
    print()
    
    # Check dependencies
    if not check_dependencies():
        sys.exit(1)
    
    # Create and run game
    game = BombermanGame()
    game.run()
    
    print("\nThanks for playing Bomberman Legendary!")


if __name__ == "__main__":
    main()
