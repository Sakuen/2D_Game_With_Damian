# Mario's Adventure - 2D Platformer Game

A classic 2D platformer game inspired by Super Mario Bros, built with Python and Ursina Engine.

## Features

- **Classic Platformer Gameplay**: Jump, run, and explore levels
- **Mario-style Physics**: Authentic jumping and movement mechanics
- **Multiple Levels**: Procedurally generated and hand-crafted levels
- **Enemies**: Goombas, Koopas, Piranha Plants, and more
- **Power-ups**: Mushrooms, Fire Flowers, Stars, and 1-Up items
- **Collectibles**: Coins and various power-ups to collect
- **Scoring System**: Points for coins, enemies defeated, and time bonuses
- **Lives System**: Lose lives when taking damage, gain extra lives with power-ups

## Installation

1. **Clone or download** the project files
2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Run the game**:
   ```bash
   python main.py
   ```

## Controls

- **A/D or Left/Right Arrow**: Move left/right
- **Space or W/Up Arrow**: Jump
- **Hold Space**: Charge jump for higher jumps
- **Escape**: Pause game (when implemented)

## Project Structure

```
marios_adventure/
├── src/
│   ├── core/
│   │   ├── game_engine.py      # Main game engine and state management
│   │   └── __init__.py
│   ├── entities/
│   │   ├── player.py           # Player character with Mario mechanics
│   │   ├── enemy.py            # Enemy AI and behaviors
│   │   ├── collectible.py      # Coins, power-ups, and collectibles
│   │   └── __init__.py
│   ├── levels/
│   │   ├── level_manager.py    # Level loading and creation
│   │   └── __init__.py
│   ├── systems/
│   │   ├── collision_system.py # Collision detection and resolution
│   │   ├── physics_system.py   # Physics simulation
│   │   └── __init__.py
│   ├── ui/
│   │   └── __init__.py         # UI components (to be implemented)
│   └── utils/
│       └── __init__.py         # Utility functions (to be implemented)
├── assets/
│   ├── images/                 # Game sprites and textures
│   ├── sounds/                 # Sound effects and music
│   └── levels/                 # Level data files
├── config.py                   # Game configuration settings
├── main.py                     # Game entry point
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Game Mechanics

### Player Abilities

- **Basic Jump**: Press jump button for standard jump
- **Charged Jump**: Hold jump button to charge for higher jumps
- **Running**: Hold movement while grounded to build momentum
- **Power-ups**:
  - **Mushroom**: Makes Mario bigger and gives extra life
  - **Fire Flower**: Allows Mario to throw fireballs
  - **Star**: Makes Mario invincible and faster for limited time

### Enemies

- **Goomba**: Basic walking enemy, defeated by jumping on
- **Koopa Troopa**: Walking turtle that can be stomped into shell
- **Piranha Plant**: Emerges from pipes to attack
- **Lakitu**: Flying enemy that throws projectiles

### Scoring

- **Coins**: 100 points each
- **Power-ups**: 1000 points
- **Enemies**: 100-200 points depending on enemy type
- **Time Bonus**: Points for completing level quickly

## Development

### Adding New Features

1. **New Enemy Types**: Add to `src/entities/enemy.py`
2. **New Power-ups**: Add to `src/entities/collectible.py`
3. **New Levels**: Create in `src/levels/level_manager.py`
4. **UI Elements**: Add to `src/ui/`
5. **Sound Effects**: Place in `assets/sounds/`

### Code Style

- Follow PEP 8 Python style guidelines
- Use descriptive variable and function names
- Add docstrings to all classes and functions
- Keep functions small and focused on single responsibilities

### Testing

Run tests with:
```bash
python -m pytest tests/
```

## Dependencies

- **Ursina**: 2D/3D game engine for Python
- **NumPy**: Mathematical operations
- **Pillow**: Image processing for textures

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new features
5. Submit a pull request

## License

This project is open source. Feel free to use, modify, and distribute.

## Future Plans

- [ ] Sound effects and background music
- [ ] More enemy types and bosses
- [ ] Multiplayer support
- [ ] Level editor
- [ ] Achievement system
- [ ] Save/load game progress
- [ ] Mobile platform support
