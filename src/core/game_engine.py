"""
Core Game Engine
Handles the main game loop, state management, and coordination of all systems.
"""

from ursina import *
from enum import Enum
from config import Config
from entities.player import Player
from systems.collision_system import CollisionSystem, CollisionType
from systems.physics_system import PhysicsSystem
from levels.level_manager import LevelManager
from entities.enemy import Goomba, Koopa, PiranhaPlant
from entities.collectible import Coin, Mushroom, QuestionBlock

class GameState(Enum):
    MENU = "menu"
    PLAYING = "playing"
    PAUSED = "paused"
    GAME_OVER = "game_over"
    LEVEL_COMPLETE = "level_complete"

class GameEngine(Entity):
    """Main game engine that coordinates all game systems."""

    def __init__(self):
        self.state = GameState.MENU
        self.score = 0
        self.lives = Config.INITIAL_LIVES
        self.current_level = 1
        self.time_remaining = Config.TIME_LIMIT

        # Initialize core systems
        self.player = None
        self.camera_controller = None
        self.level_manager = None
        self.ui_manager = None
        self.physics_system = None
        self.collision_system = None

        # Game objects
        self.entities = []
        self.platforms = []
        self.enemies = []
        self.collectibles = []

        # Initialize the game
        self._initialize_game()

        # Start the game automatically
        self.start_game()

    def _initialize_game(self):
        """Initialize all game systems and components."""
        # Set up camera
        camera.orthographic = True
        camera.fov = 25  # Increased FOV for better visibility
        camera.position = (0, 0, -10)

        # Create sky background
        self.sky = Entity(
            model='quad',
            scale=(Config.LEVEL_WIDTH * Config.TILE_SIZE * 2, Config.LEVEL_HEIGHT * Config.TILE_SIZE * 2),
            color=color.rgb(*Config.SKY_BLUE),
            z=10
        )

        # Initialize core systems
        self.collision_system = CollisionSystem()
        self.physics_system = PhysicsSystem()
        self.level_manager = LevelManager(self.collision_system)

        # Initialize game components
        self._init_player()
        self._init_camera()
        self._init_ui()

        # Set up input handling
        self._setup_input()

    def _init_physics(self):
        """Initialize physics system."""
        # Physics system will be implemented in systems/physics.py
        pass

    def _init_collision(self):
        """Initialize collision detection system."""
        # Collision system will be implemented in systems/collision.py
        pass

    def _init_player(self):
        """Initialize player character."""
        spawn_point = (0, 100, 0)  # Default spawn point
        self.player = Player(spawn_point, self.collision_system)

        # Add player to physics system
        self.player_body = self.physics_system.add_body(self.player, mass=1.0, gravity_scale=1.0)

        # Add player to collision system
        self.collision_system.add_collider(
            self.player,
            collision_type=CollisionType.SOLID,
            is_static=False
        )

    def _init_camera(self):
        """Initialize camera controller."""
        self.camera_controller = Entity(parent=self.player)
        camera.parent = self.camera_controller
        camera.position = (0, 0, -10)

    def _init_ui(self):
        """Initialize UI system."""
        # UI elements will be implemented in ui/
        self.score_text = Text(
            text=f"Score: {self.score}",
            position=(-0.85, 0.45),
            scale=2
        )

        self.lives_text = Text(
            text=f"Lives: {self.lives}",
            position=(-0.85, 0.4),
            scale=2
        )

        self.time_text = Text(
            text=f"Time: {self.time_remaining}",
            position=(0.7, 0.45),
            scale=2
        )

    def _setup_input(self):
        """Set up input handling."""
        # Basic input setup - will be expanded
        pass

    def update(self):
        """Main game update loop called every frame."""
        if self.state == GameState.PLAYING:
            self._update_gameplay()
        elif self.state == GameState.MENU:
            self._update_menu()
        elif self.state == GameState.PAUSED:
            self._update_paused()

        # Update all systems every frame
        self._update_systems()

    def _update_systems(self):
        """Update all game systems."""
        # Update physics
        self.physics_system.update(time.dt)

        # Update collision system
        self.collision_system.update()

        # Update player
        if hasattr(self, 'player'):
            self.player.update()

        # Update enemies
        for enemy in self.enemies:
            enemy.update()

        # Update collectibles
        for collectible in self.collectibles:
            collectible.update()

    def _update_gameplay(self):
        """Update gameplay systems."""
        # Update timer
        self.time_remaining -= time.dt
        if self.time_remaining <= 0:
            self.time_remaining = 0
            self.game_over()

        # Update UI
        self.score_text.text = f"Score: {self.score}"
        self.lives_text.text = f"Lives: {self.lives}"
        self.time_text.text = f"Time: {int(self.time_remaining)}"

        # Update camera to follow player
        target_x = self.player.x
        camera.x = lerp(camera.x, target_x, Config.CAMERA_SMOOTHING)

    def _update_menu(self):
        """Update menu state."""
        pass

    def _update_paused(self):
        """Update paused state."""
        pass

    def _update_game_over(self):
        """Update game over state."""
        pass

    def start_game(self):
        """Start the game."""
        self.state = GameState.PLAYING
        self._load_level(1)

    def pause_game(self):
        """Pause the game."""
        if self.state == GameState.PLAYING:
            self.state = GameState.PAUSED
        elif self.state == GameState.PAUSED:
            self.state = GameState.PLAYING

    def game_over(self):
        """Handle game over."""
        self.state = GameState.GAME_OVER

    def level_complete(self):
        """Handle level completion."""
        self.state = GameState.LEVEL_COMPLETE
        self.current_level += 1

    def _load_level(self, level_number):
        """Load a specific level."""
        # Level loading will be implemented in levels/
        self._create_test_level()

    def _create_test_level(self):
        """Create a simple test level for demonstration."""
        # Load level using level manager
        level = self.level_manager.create_mario_level_1_1()
        self.level_manager.load_level(level)

        # Set player spawn point
        spawn_point = self.level_manager.get_spawn_point()
        self.player.position = spawn_point

        # Add some enemies
        self._add_test_enemies()

        # Add collectibles
        self._add_test_collectibles()

    def _add_test_enemies(self):
        """Add test enemies to the level."""
        # Add some Goombas
        goomba1 = Goomba((-150, 100, 0), collision_system=self.collision_system)
        goomba2 = Goomba((100, 100, 0), collision_system=self.collision_system)
        goomba3 = Goomba((300, 200, 0), collision_system=self.collision_system)

        self.enemies.extend([goomba1, goomba2, goomba3])

        # Add collision for enemies
        for enemy in self.enemies:
            self.collision_system.add_collider(
                enemy,
                collision_type=CollisionType.DAMAGE,
                is_static=False
            )

    def _add_test_collectibles(self):
        """Add test collectibles to the level."""
        # Add some coins
        coin1 = Coin((-100, 150, 0))
        coin2 = Coin((50, 180, 0))
        coin3 = Coin((250, 250, 0))

        # Add a mushroom
        mushroom1 = Mushroom((150, 150, 0))

        # Add question blocks
        qblock1 = QuestionBlock((-50, 180, 0))
        qblock2 = QuestionBlock((200, 220, 0))

        self.collectibles.extend([coin1, coin2, coin3, mushroom1, qblock1, qblock2])

        # Add collision for collectibles
        for collectible in self.collectibles:
            self.collision_system.add_collider(
                collectible,
                collision_type=CollisionType.COLLECTIBLE,
                is_static=False
            )

    def add_score(self, points):
        """Add points to the score."""
        self.score += points

    def lose_life(self):
        """Handle losing a life."""
        self.lives -= 1
        if self.lives <= 0:
            self.game_over()
        else:
            # Reset player position
            self.player.position = (0, 0, 0)

    def reset_game(self):
        """Reset the game to initial state."""
        self.score = 0
        self.lives = Config.INITIAL_LIVES
        self.current_level = 1
        self.time_remaining = Config.TIME_LIMIT
        self.state = GameState.MENU
