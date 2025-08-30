"""
Level Manager
Handles loading, creating, and managing game levels.
"""

from ursina import *
from config import Config
from systems.collision_system import CollisionType

class Tile:
    """Represents a single tile in the level."""

    def __init__(self, tile_type, position):
        self.type = tile_type
        self.position = position
        self.entity = None
        self.collision_type = CollisionType.SOLID

    def create_entity(self):
        """Create the visual entity for this tile."""
        colors = {
            'ground': color.green,
            'brick': color.brown,
            'pipe': color.green,
            'cloud': color.white,
            'castle': color.gray,
            'flag': color.red
        }

        self.entity = Entity(
            model='quad',
            scale=Config.TILE_SIZE,
            position=self.position,
            color=colors.get(self.type, color.gray)
        )

        return self.entity

class Level:
    """Represents a complete game level."""

    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.tiles = []
        self.entities = []
        self.spawn_point = (0, 0)
        self.flag_position = (width * Config.TILE_SIZE - Config.TILE_SIZE, Config.TILE_SIZE * 2)

        # Initialize empty tile grid
        self.tile_grid = [[None for _ in range(height)] for _ in range(width)]

    def set_tile(self, x, y, tile_type):
        """Set a tile at the specified grid position."""
        if 0 <= x < self.width and 0 <= y < self.height:
            tile = Tile(tile_type, (x * Config.TILE_SIZE - self.width * Config.TILE_SIZE // 2,
                                   y * Config.TILE_SIZE - self.height * Config.TILE_SIZE // 2))
            self.tile_grid[x][y] = tile
            self.tiles.append(tile)

    def get_tile(self, x, y):
        """Get the tile at the specified grid position."""
        if 0 <= x < self.width and 0 <= y < self.height:
            return self.tile_grid[x][y]
        return None

    def create_level_entities(self):
        """Create all visual entities for the level."""
        for tile in self.tiles:
            tile.create_entity()
            self.entities.append(tile.entity)

class LevelManager:
    """Manages level loading and creation."""

    def __init__(self, collision_system=None):
        self.collision_system = collision_system
        self.current_level = None
        self.level_entities = []

    def create_test_level(self):
        """Create a simple test level for development."""
        level = Level(40, 20)  # 40 tiles wide, 20 tiles tall

        # Create ground
        for x in range(level.width):
            level.set_tile(x, 0, 'ground')
            level.set_tile(x, 1, 'ground')

        # Create some platforms
        for x in range(5, 15):
            level.set_tile(x, 4, 'brick')

        for x in range(20, 30):
            level.set_tile(x, 6, 'brick')

        for x in range(15, 25):
            level.set_tile(x, 8, 'brick')

        # Create pipes
        level.set_tile(10, 2, 'pipe')
        level.set_tile(10, 3, 'pipe')
        level.set_tile(25, 2, 'pipe')
        level.set_tile(25, 3, 'pipe')

        # Create flag pole
        for y in range(2, 15):
            level.set_tile(38, y, 'flag')

        # Set spawn point
        level.spawn_point = (-level.width * Config.TILE_SIZE // 2 + Config.TILE_SIZE, Config.TILE_SIZE * 3)

        return level

    def create_mario_level_1_1(self):
        """Create a level inspired by Super Mario Bros World 1-1."""
        level = Level(80, 25)  # Larger level

        # Create ground
        for x in range(level.width):
            level.set_tile(x, 0, 'ground')
            level.set_tile(x, 1, 'ground')

        # Create hills and terrain variation
        # Hill 1
        for x in range(5, 12):
            for y in range(2, 5):
                if x >= 8 and y >= 3:  # Create hill shape
                    level.set_tile(x, y, 'ground')

        # Hill 2
        for x in range(15, 22):
            for y in range(2, 6):
                if x >= 18 and y >= 4:  # Create hill shape
                    level.set_tile(x, y, 'ground')

        # Underground section
        for x in range(30, 45):
            for y in range(0, 8):
                if y < 2 or (y >= 2 and x in [30, 31, 43, 44]):  # Create tunnel
                    level.set_tile(x, y, 'brick')

        # Floating platforms
        for x in range(10, 15):
            level.set_tile(x, 8, 'brick')

        for x in range(20, 25):
            level.set_tile(x, 10, 'brick')

        for x in range(35, 40):
            level.set_tile(x, 12, 'brick')

        # Pipes
        level.set_tile(12, 2, 'pipe')
        level.set_tile(12, 3, 'pipe')
        level.set_tile(28, 2, 'pipe')
        level.set_tile(28, 3, 'pipe')
        level.set_tile(28, 4, 'pipe')  # Taller pipe

        # Stairs
        for i in range(5):
            for j in range(i + 1):
                level.set_tile(50 + i, 2 + j, 'brick')

        # Flag pole
        for y in range(2, 20):
            level.set_tile(78, y, 'flag')

        # Set spawn point
        level.spawn_point = (-level.width * Config.TILE_SIZE // 2 + Config.TILE_SIZE * 2, Config.TILE_SIZE * 3)

        return level

    def load_level(self, level):
        """Load a level into the game world."""
        self.unload_current_level()
        self.current_level = level

        # Create level entities
        level.create_level_entities()
        self.level_entities = level.entities

        # Add collision boxes for solid tiles
        if self.collision_system:
            for tile in level.tiles:
                if tile.type in ['ground', 'brick', 'pipe']:
                    self.collision_system.add_collider(
                        tile.entity,
                        collision_type=CollisionType.SOLID,
                        is_static=True
                    )

    def unload_current_level(self):
        """Unload the current level."""
        if self.current_level:
            # Remove all level entities
            for entity in self.level_entities:
                destroy(entity)
            self.level_entities.clear()

            # Clear collision system if available
            if self.collision_system:
                # Note: In a real implementation, we'd need to track which colliders belong to the level
                # and remove only those. For now, we'll clear all static colliders.
                pass

        self.current_level = None

    def get_spawn_point(self):
        """Get the player spawn point for the current level."""
        if self.current_level:
            return self.current_level.spawn_point
        return (0, 0)

    def check_level_complete(self, player_position):
        """Check if the level is completed based on player position."""
        if self.current_level:
            flag_x = self.current_level.flag_position[0]
            return player_position.x >= flag_x
        return False

    def create_level_from_data(self, level_data):
        """Create a level from level data (could be loaded from file)."""
        # This method would parse level data from a file or string
        # For now, just return a test level
        return self.create_test_level()

    def save_level(self, level, filename):
        """Save a level to a file."""
        # Implementation for saving levels to files
        pass

    def load_level_from_file(self, filename):
        """Load a level from a file."""
        # Implementation for loading levels from files
        pass
