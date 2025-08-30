#!/usr/bin/env python3
"""
Run script for Mario's Adventure
This script sets up the Python path and runs the game.
"""

import sys
import os

def main():
    """Run the game."""
    # Add src directory to path
    src_path = os.path.join(os.path.dirname(__file__), 'src')
    sys.path.insert(0, src_path)

    # Import and run the main game
    from core.game_engine import GameEngine

    # Create game engine (it will handle Ursina initialization)
    game_engine = GameEngine()

    # Start the game
    game_engine.start_game()

if __name__ == "__main__":
    main()
