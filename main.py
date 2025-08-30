#!/usr/bin/env python3
"""
Mario's Adventure - A 2D Platformer Game
Main entry point for the game application.
"""

import sys
import os

# Add src directory to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from ursina import *
from config import Config
from core.game_engine import GameEngine

def main():
    """Main entry point for the game."""
    try:
        # Initialize Ursina application
        app = Ursina(
            title=Config.WINDOW_TITLE,
            size=(Config.WINDOW_WIDTH, Config.WINDOW_HEIGHT),
            fullscreen=False,
            vsync=True
        )

        # Set window properties
        window.borderless = False
        window.exit_button.visible = True
        window.fps_counter.enabled = True

        # Initialize game engine
        game_engine = GameEngine()

        # Start the game
        app.run()

    except Exception as e:
        print(f"Error starting game: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
