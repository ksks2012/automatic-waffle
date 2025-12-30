"""
Main game entry point
"""

import pygame
import sys
from game.core.state_manager import GameStateManager
from game.states.menu_state import MenuState
from game.states.game_state import GamePlayState
from game.states.map_state import MapState
from game.states.codex_state import CodexState
from game.states.game_over_state import GameOverState
from game.constants import (
    SCREEN_WIDTH, SCREEN_HEIGHT, FPS,
    STATE_MENU, STATE_GAME, STATE_MAP, STATE_CODEX, STATE_GAME_OVER
)


class Game:
    """Main game class"""
    
    def __init__(self):
        # Initialize Pygame
        pygame.init()
        pygame.display.set_caption("Hero Tower - Roguelike")
        
        # Create screen
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        self.clock = pygame.time.Clock()
        self.running = True
        
        # Initialize state manager
        self.state_manager = GameStateManager()
        
        # Register states
        self.state_manager.register_state(STATE_MENU, MenuState(self.state_manager))
        self.state_manager.register_state(STATE_GAME, GamePlayState(self.state_manager))
        self.state_manager.register_state(STATE_MAP, MapState(self.state_manager))
        self.state_manager.register_state(STATE_CODEX, CodexState(self.state_manager))
        self.state_manager.register_state(STATE_GAME_OVER, GameOverState(self.state_manager))
        
        # Start with menu
        self.state_manager.change_state(STATE_MENU)
    
    def run(self):
        """Main game loop"""
        while self.running:
            # Calculate delta time
            dt = self.clock.tick(FPS) / 1000.0  # Convert to seconds
            
            # Handle events
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                else:
                    self.state_manager.handle_event(event)
            
            # Update
            self.state_manager.update(dt)
            
            # Render
            self.state_manager.render(self.screen)
            pygame.display.flip()
        
        # Cleanup
        pygame.quit()
        sys.exit()


def main():
    """Main entry point"""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
