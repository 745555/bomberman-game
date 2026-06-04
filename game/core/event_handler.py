"""
Event Handler
Handles all user input events
"""

import pygame
from game.core.game_state import GameState


class EventHandler:
    """Handles user input events"""
    
    def __init__(self, game_engine):
        self.game_engine = game_engine
    
    def handle_events(self) -> bool:
        """Handle all events, return False to quit"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if not self._handle_key_down(event.key):
                    return False
        
        return True
    
    def _handle_key_down(self, key: int) -> bool:
        """Handle key press events"""
        game = self.game_engine
        
        if game.state == GameState.PLAYING:
            return self._handle_playing_keys(key)
        elif game.state == GameState.PAUSED:
            if key == pygame.K_ESCAPE:
                game.state = GameState.PLAYING
                game.sound_manager.play_sound('pause')
                game.sound_manager.resume_music()
            return True
        elif game.state == GameState.STAGE_CLEAR:
            return self._handle_stage_clear_keys(key)
        elif game.state == GameState.WIN:
            return self._handle_win_keys(key)
        elif game.state == GameState.LOSE:
            return self._handle_lose_keys(key)
        
        return True
    
    def _handle_playing_keys(self, key: int) -> bool:
        """Handle keys during gameplay"""
        game = self.game_engine
        
        if key == pygame.K_SPACE:
            game.try_place_bomb()
        elif key == pygame.K_e:
            game.activate_time_slow()
        elif key == pygame.K_q:
            game.activate_slow_enemies()
        elif key == pygame.K_r:
            game.reset_game()
        elif key == pygame.K_ESCAPE:
            game.state = GameState.PAUSED
            game.sound_manager.play_sound('pause')
            game.sound_manager.pause_music()
        
        return True
    
    def _handle_stage_clear_keys(self, key: int) -> bool:
        """Handle keys during stage clear"""
        game = self.game_engine
        
        if key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            game.next_stage()
        elif key == pygame.K_r:
            game.reset_game()
        
        return True
    
    def _handle_win_keys(self, key: int) -> bool:
        """Handle keys during win / victory celebration"""
        game = self.game_engine

        if game.victory_celebration and game.victory_celebration.active:
            if key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                game.victory_celebration.skip_to_end()
            return True

        if key == pygame.K_r:
            game.reset_game()
        
        return True
    
    def _handle_lose_keys(self, key: int) -> bool:
        """Handle keys during lose screen"""
        game = self.game_engine
        
        if key == pygame.K_r:
            game.reset_game()
        
        return True
