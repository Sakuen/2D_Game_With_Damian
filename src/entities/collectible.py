"""
Collectible Items
Coins, power-ups, and other collectible entities.
"""

from ursina import *
from enum import Enum
from config import Config
from systems.collision_system import CollisionType

class CollectibleType(Enum):
    COIN = "coin"
    MUSHROOM = "mushroom"
    FIRE_FLOWER = "fire_flower"
    STAR = "star"
    ONE_UP = "one_up"

class CollectibleState(Enum):
    SPAWNED = "spawned"
    COLLECTED = "collected"
    DESPAWNING = "despawning"

class Collectible(Entity):
    """Base collectible class."""

    def __init__(self, collectible_type, position=(0, 0)):
        super().__init__(
            model='quad',
            scale=Config.TILE_SIZE,
            position=position
        )

        self.collectible_type = collectible_type
        self.state = CollectibleState.SPAWNED
        self.spawn_time = time.time()
        self.lifetime = 10.0  # Despawn after 10 seconds if not collected

        # Animation properties
        self.animation_timer = 0
        self.bob_height = 10
        self.original_y = position[1]

        # Set type-specific properties
        self._setup_collectible_type()

        # Collision setup
        self.collision_type = CollisionType.COLLECTIBLE

    def _setup_collectible_type(self):
        """Set up collectible-specific properties."""
        if self.collectible_type == CollectibleType.COIN:
            self.color = color.yellow
            self.scale = (Config.TILE_SIZE * 0.8, Config.TILE_SIZE * 0.8)
        elif self.collectible_type == CollectibleType.MUSHROOM:
            self.color = color.red
            self.scale = Config.TILE_SIZE
        elif self.collectible_type == CollectibleType.FIRE_FLOWER:
            self.color = color.orange
            self.scale = Config.TILE_SIZE
        elif self.collectible_type == CollectibleType.STAR:
            self.color = color.white
            self.scale = Config.TILE_SIZE
        elif self.collectible_type == CollectibleType.ONE_UP:
            self.color = color.green
            self.scale = Config.TILE_SIZE

    def update(self):
        """Update collectible behavior."""
        if self.state == CollectibleState.COLLECTED:
            return

        self._update_animation()
        self._check_lifetime()

    def _update_animation(self):
        """Update collectible animation."""
        self.animation_timer += time.dt

        # Bobbing animation
        bob_offset = math.sin(self.animation_timer * 3) * self.bob_height
        self.y = self.original_y + bob_offset

        # Spinning animation for coins
        if self.collectible_type == CollectibleType.COIN:
            self.rotation_z = self.animation_timer * 180

        # Pulsing animation for power-ups
        elif self.collectible_type in [CollectibleType.MUSHROOM, CollectibleType.FIRE_FLOWER, CollectibleType.STAR]:
            pulse = 1 + math.sin(self.animation_timer * 4) * 0.1
            self.scale = Vec2(Config.TILE_SIZE * pulse, Config.TILE_SIZE * pulse)

    def _check_lifetime(self):
        """Check if collectible should despawn."""
        if time.time() - self.spawn_time > self.lifetime:
            self.despawn()

    def collect(self, collector):
        """Handle collection by a player or entity."""
        if self.state != CollectibleState.SPAWNED:
            return

        self.state = CollectibleState.COLLECTED

        # Collection effect
        self._play_collection_effect()

        # Apply effect to collector
        self._apply_effect(collector)

        # Destroy after effect
        invoke(destroy, self, delay=0.5)

    def _play_collection_effect(self):
        """Play collection animation/effect."""
        # Scale up animation
        self.animate_scale(Vec2(Config.TILE_SIZE * 2, Config.TILE_SIZE * 2), duration=0.2)

        # Fade out
        self.animate('color', color.clear, duration=0.5)

    def _apply_effect(self, collector):
        """Apply the collectible's effect to the collector."""
        if self.collectible_type == CollectibleType.COIN:
            if hasattr(collector, 'add_score'):
                collector.add_score(Config.COIN_VALUE)
        elif self.collectible_type == CollectibleType.MUSHROOM:
            if hasattr(collector, 'power_up'):
                collector.power_up("mushroom")
        elif self.collectible_type == CollectibleType.FIRE_FLOWER:
            if hasattr(collector, 'power_up'):
                collector.power_up("fire_flower")
        elif self.collectible_type == CollectibleType.STAR:
            if hasattr(collector, 'power_up'):
                collector.power_up("star")
        elif self.collectible_type == CollectibleType.ONE_UP:
            if hasattr(collector, 'gain_life'):
                collector.gain_life()

    def despawn(self):
        """Despawn the collectible without collection."""
        self.state = CollectibleState.DESPAWNING
        self.animate('color', color.clear, duration=0.3)
        invoke(destroy, self, delay=0.3)

    def on_collision(self, other_entity, collision_info):
        """Handle collisions."""
        if other_entity.__class__.__name__ == 'Player':
            self.collect(other_entity)

class Coin(Collectible):
    """Coin collectible."""

    def __init__(self, position=(0, 0)):
        super().__init__(CollectibleType.COIN, position)

class Mushroom(Collectible):
    """Super Mushroom power-up."""

    def __init__(self, position=(0, 0)):
        super().__init__(CollectibleType.MUSHROOM, position)

class FireFlower(Collectible):
    """Fire Flower power-up."""

    def __init__(self, position=(0, 0)):
        super().__init__(CollectibleType.FIRE_FLOWER, position)

class Star(Collectible):
    """Star power-up."""

    def __init__(self, position=(0, 0)):
        super().__init__(CollectibleType.STAR, position)

class OneUp(Collectible):
    """1-Up Mushroom."""

    def __init__(self, position=(0, 0)):
        super().__init__(CollectibleType.ONE_UP, position)

class QuestionBlock(Entity):
    """Question block that contains collectibles."""

    def __init__(self, position=(0, 0), collectible_type=CollectibleType.COIN, used_color=color.gray):
        super().__init__(
            model='quad',
            scale=Config.TILE_SIZE,
            position=position,
            color=color.yellow
        )

        self.collectible_type = collectible_type
        self.used_color = used_color
        self.is_used = False
        self.bounce_height = 8

        # Collision setup
        self.collision_type = CollisionType.SOLID

    def hit(self, hitter):
        """Handle being hit by player."""
        if self.is_used:
            return

        self.is_used = True

        # Bounce animation
        original_y = self.y
        self.animate_y(original_y + self.bounce_height, duration=0.1)
        invoke(self.animate_y, original_y, delay=0.1)

        # Change color to show it's used
        self.animate_color(self.used_color, duration=0.2)

        # Spawn collectible above block
        spawn_pos = (self.x, self.y + Config.TILE_SIZE)
        self._spawn_collectible(spawn_pos)

    def _spawn_collectible(self, position):
        """Spawn the collectible from this block."""
        if self.collectible_type == CollectibleType.COIN:
            Coin(position)
        elif self.collectible_type == CollectibleType.MUSHROOM:
            Mushroom(position)
        elif self.collectible_type == CollectibleType.FIRE_FLOWER:
            FireFlower(position)
        elif self.collectible_type == CollectibleType.STAR:
            Star(position)
        elif self.collectible_type == CollectibleType.ONE_UP:
            OneUp(position)

class BrickBlock(Entity):
    """Breakable brick block."""

    def __init__(self, position=(0, 0)):
        super().__init__(
            model='quad',
            scale=Config.TILE_SIZE,
            position=position,
            color=color.brown
        )

        self.collision_type = CollisionType.SOLID

    def hit(self, hitter):
        """Handle being hit by player."""
        # Only break if player is big/super
        if hasattr(hitter, 'power_level') and hitter.power_level > 0:
            self._break()

    def _break(self):
        """Break the brick block."""
        # Create break effect (particles)
        self._create_break_particles()

        # Destroy block
        destroy(self)

    def _create_break_particles(self):
        """Create particle effect for breaking."""
        # Create 4 small brick pieces that fly out
        directions = [(1, 1), (1, -1), (-1, 1), (-1, -1)]

        for dx, dy in directions:
            particle = Entity(
                model='quad',
                scale=Config.TILE_SIZE * 0.3,
                position=self.position,
                color=color.brown
            )

            # Animate flying out
            end_pos = (self.x + dx * 30, self.y + dy * 30)
            particle.animate_position(end_pos, duration=0.5)
            particle.animate_scale(Vec2(0, 0), duration=0.5)

            # Destroy after animation
            invoke(destroy, particle, delay=0.5)
