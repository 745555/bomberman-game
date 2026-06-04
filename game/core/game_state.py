"""
Game State
Manages different game states and transitions
"""

from enum import Enum


class GameState(Enum):
    """Game states"""
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    STAGE_CLEAR = "stage_clear"
    WIN = "win"
    LOSE = "lose"
    SETTINGS = "settings"
    GAME_OVER = "game_over"


class StateManager:
    """Manages game state transitions"""
    
    def __init__(self):
        self.current_state = GameState.MENU
        self.previous_state = None
        self.state_stack = []
    
    def change_state(self, new_state: GameState):
        """Change to a new state"""
        self.previous_state = self.current_state
        self.current_state = new_state
    
    def push_state(self, new_state: GameState):
        """Push a new state onto the stack"""
        self.state_stack.append(self.current_state)
        self.current_state = new_state
    
    def pop_state(self):
        """Pop the current state and return to previous"""
        if self.state_stack:
            self.current_state = self.state_stack.pop()
    
    def is_state(self, state: GameState) -> bool:
        """Check if current state matches"""
        return self.current_state == state
    
    def is_playable(self) -> bool:
        """Check if game is in a playable state"""
        return self.current_state in [GameState.PLAYING, GameState.PAUSED]
    
    def is_game_over(self) -> bool:
        """Check if game is over"""
        return self.current_state in [GameState.WIN, GameState.LOSE, GameState.GAME_OVER]
