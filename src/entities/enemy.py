"""
Enemy Entities
Various enemy types with different behaviors and AI.
"""

from ursina import *
from enum import Enum
from config import Config
from systems.collision_system import CollisionType

class EnemyType(Enum):
    GOOMBA = "goomba"
    KOOPA = "koopa"
    PIRANHA_PLANT = "piranha_plant"
    LAKITU = "lakitu"

class EnemyState(Enum):
    IDLE = "idle"
    WALKING = "walking"
    TURNING = "turning"
    STOMPED = "stomped"
    DEAD = "dead"

class Enemy(Entity):
    """Base enemy class with common enemy behavior."""

    def __init__(self, enemy_type, position=(0, 0), speed=50, collision_system=None):
        super().__init__(
            model='quad',
            scale=Config.TILE_SIZE,
            position=position
        )

        self.enemy_type = enemy_type
        self.speed = speed
        self.direction = -1  # -1 = left, 1 = right
        self.state = EnemyState.WALKING
        self.collision_system = collision_system

        # Physics properties
        self.velocity = Vec2(0, 0)
        self.gravity = Config.GRAVITY
        self.is_grounded = False

        # Animation properties
        self.animation_timer = 0
        self.walk_cycle = 0

        # Set enemy-specific properties
        self._setup_enemy_type()

        # Collision setup
        self.collision_type = CollisionType.DAMAGE

    def _setup_enemy_type(self):
        """Set up enemy-specific properties based on type."""
        if self.enemy_type == EnemyType.GOOMBA:
            self.color = color.brown
            self.scale = (Config.TILE_SIZE, Config.TILE_SIZE)
        elif self.enemy_type == EnemyType.KOOPA:
            self.color = color.green
            self.scale = (Config.TILE_SIZE, Config.TILE_SIZE * 1.5)
        elif self.enemy_type == EnemyType.PIRANHA_PLANT:
            self.color = color.red
            self.scale = (Config.TILE_SIZE, Config.TILE_SIZE * 2)
        elif self.enemy_type == EnemyType.LAKITU:
            self.color = color.blue
            self.scale = (Config.TILE_SIZE, Config.TILE_SIZE)

    def update(self):
        """Update enemy behavior."""
        if self.state == EnemyState.DEAD:
            return

        self._update_physics()
        self._update_ai()
        self._update_animation()
        self._handle_collisions()
        self._check_grounded()

    def _update_physics(self):
        """Update enemy physics."""
        # Apply gravity
        if not self.is_grounded:
            self.velocity.y -= self.gravity * time.dt
        else:
            self.velocity.y = 0

        # Apply horizontal movement
        if self.state == EnemyState.WALKING:
            self.velocity.x = self.direction * self.speed

        # Update position
        self.x += self.velocity.x * time.dt
        self.y += self.velocity.y * time.dt

    def _update_ai(self):
        """Update enemy AI behavior."""
        if self.enemy_type == EnemyType.GOOMBA:
            self._goomba_ai()
        elif self.enemy_type == EnemyType.KOOPA:
            self._koopa_ai()
        elif self.enemy_type == EnemyType.PIRANHA_PLANT:
            self._piranha_ai()
        elif self.enemy_type == EnemyType.LAKITU:
            self._lakitu_ai()

    def _goomba_ai(self):
        """Simple walking AI that turns at edges."""
        # Basic edge detection would be handled by collision system
        # For now, just walk back and forth
        pass

    def _koopa_ai(self):
        """Koopa Troopa AI - walks and can be stomped into shell."""
        pass

    def _piranha_ai(self):
        """Piranha Plant AI - emerges from pipes periodically."""
        # Move up and down from pipe
        if self.state == EnemyState.IDLE:
            # Wait for player to get close, then emerge
            pass

    def _lakitu_ai(self):
        """Lakitu AI - flies around and throws spiny eggs."""
        pass

    def _update_animation(self):
        """Update enemy animation."""
        if self.state == EnemyState.WALKING:
            self.animation_timer += time.dt
            if self.animation_timer > 0.2:  # Animation speed
                self.walk_cycle = (self.walk_cycle + 1) % 2
                self.animation_timer = 0

                # Simple animation by changing color slightly
                if self.walk_cycle == 0:
                    self.color = self.color * 0.9
                else:
                    self.color = self.color * 1.1

    def take_damage(self, damage_type="stomp"):
        """Handle taking damage."""
        if damage_type == "stomp":
            if self.enemy_type == EnemyType.GOOMBA:
                self._die()
            elif self.enemy_type == EnemyType.KOOPA:
                # Koopa goes into shell
                self.state = EnemyState.STOMPED
                self.scale_y = Config.TILE_SIZE * 0.5
                self.velocity.x = 0
        elif damage_type == "fireball":
            self._die()
        elif damage_type == "shell":
            self._die()

    def _die(self):
        """Handle enemy death."""
        self.state = EnemyState.DEAD
        self.color = color.gray

        # Death animation - could add particle effects here
        self.velocity.y = 200  # Bounce up when dying

        # Schedule destruction after animation
        invoke(destroy, self, delay=0.5)

    def _handle_collisions(self):
        """Handle collisions with environment and entities using collision system."""
        if not self.collision_system:
            return

        # Get enemy's collision box
        enemy_collider = None
        for collider in self.collision_system.collision_boxes:
            if collider.entity == self:
                enemy_collider = collider
                break

        if not enemy_collider:
            return

        # Check for collisions with solid objects
        for collider in self.collision_system.collision_boxes:
            if collider.collision_type == CollisionType.SOLID and collider.entity != self:
                # Check for overlap
                if (enemy_collider.bounds['right'] > collider.bounds['left'] and
                    enemy_collider.bounds['left'] < collider.bounds['right'] and
                    enemy_collider.bounds['top'] > collider.bounds['bottom'] and
                    enemy_collider.bounds['bottom'] < collider.bounds['top']):

                    # Calculate overlap
                    overlap_x = min(enemy_collider.bounds['right'] - collider.bounds['left'],
                                   collider.bounds['right'] - enemy_collider.bounds['left'])
                    overlap_y = min(enemy_collider.bounds['top'] - collider.bounds['bottom'],
                                   collider.bounds['top'] - enemy_collider.bounds['bottom'])

                    # Resolve collision based on smallest overlap
                    if overlap_x < overlap_y:
                        # Horizontal collision - turn around
                        self.direction *= -1
                        self.velocity.x = 0
                    else:
                        # Vertical collision
                        if enemy_collider.position.y < collider.position.y:
                            # Enemy is below, move down (land on platform)
                            self.y -= overlap_y
                            self.velocity.y = 0
                            self.is_grounded = True
                        else:
                            # Enemy is above, move up (hit ceiling)
                            self.y += overlap_y
                            self.velocity.y = 0

    def _check_grounded(self):
        """Check if enemy is grounded using collision system."""
        if not self.collision_system:
            return

        # Simple ground detection: check if enemy is close to any solid platform
        enemy_bottom = self.y - self.scale_y/2
        enemy_left = self.x - self.scale_x/2
        enemy_right = self.x + self.scale_x/2

        # Check for collisions with solid objects below
        for collider in self.collision_system.collision_boxes:
            if collider.collision_type == CollisionType.SOLID and collider.entity != self:
                # Check if enemy is standing on this platform
                platform_top = collider.bounds['top']
                platform_left = collider.bounds['left']
                platform_right = collider.bounds['right']

                # Enemy is grounded if:
                # 1. Enemy's bottom is very close to platform's top
                # 2. Enemy horizontally overlaps with platform
                if (abs(enemy_bottom - platform_top) < 2 and  # Within 2 units vertically
                    enemy_right > platform_left and enemy_left < platform_right):  # Horizontal overlap

                    self.is_grounded = True
                    return

        # No ground found
        self.is_grounded = False

    def on_collision(self, other_entity, collision_info):
        """Handle collisions with other entities."""
        if other_entity.__class__.__name__ == 'Player':
            # Check if player is stomping on enemy
            if (collision_info['direction'] == 'bottom' and
                self.state != EnemyState.DEAD):
                # Player stomped on enemy
                self.take_damage("stomp")
                # Bounce player up
                if hasattr(other_entity, 'velocity'):
                    other_entity.velocity.y = Config.PLAYER_JUMP_FORCE * 0.7
            else:
                # Player touched enemy from side - damage player
                if hasattr(other_entity, 'take_damage'):
                    other_entity.take_damage()

        elif other_entity.__class__.__name__ in ['Tile', 'Platform']:
            # Hit a wall or platform
            if collision_info['direction'] in ['left', 'right']:
                # Turn around
                self.direction *= -1
            elif collision_info['direction'] == 'bottom':
                self.is_grounded = True
                self.velocity.y = 0

class Goomba(Enemy):
    """Classic Goomba enemy."""

    def __init__(self, position=(0, 0), collision_system=None):
        super().__init__(EnemyType.GOOMBA, position, speed=30, collision_system=collision_system)

class Koopa(Enemy):
    """Koopa Troopa enemy."""

    def __init__(self, position=(0, 0), collision_system=None):
        super().__init__(EnemyType.KOOPA, position, speed=40, collision_system=collision_system)

class PiranhaPlant(Enemy):
    """Piranha Plant enemy that emerges from pipes."""

    def __init__(self, position=(0, 0), collision_system=None):
        super().__init__(EnemyType.PIRANHA_PLANT, position, speed=0, collision_system=collision_system)
        self.state = EnemyState.IDLE
        self.emerge_timer = 0
        self.emerge_duration = 2.0
        self.hide_duration = 3.0
        self.pipe_top = position[1] + Config.TILE_SIZE

    def _piranha_ai(self):
        """Piranha plant specific AI."""
        self.emerge_timer += time.dt

        if self.state == EnemyState.IDLE:
            if self.emerge_timer > self.hide_duration:
                self.state = EnemyState.WALKING  # Using WALKING for emerging
                self.emerge_timer = 0
        elif self.state == EnemyState.WALKING:
            # Emerge from pipe
            target_y = self.pipe_top
            self.y = lerp(self.y, target_y, 0.05)

            if abs(self.y - target_y) < 5:
                # Fully emerged, wait then hide
                if self.emerge_timer > self.emerge_duration:
                    self.state = EnemyState.IDLE
                    self.emerge_timer = 0
        else:
            # Hide in pipe
            target_y = self.position[1] - Config.TILE_SIZE
            self.y = lerp(self.y, target_y, 0.05)

class Lakitu(Enemy):
    """Lakitu enemy that flies and throws projectiles."""

    def __init__(self, position=(0, 0), collision_system=None):
        super().__init__(EnemyType.LAKITU, position, speed=60, collision_system=collision_system)
        self.fly_height = position[1] + Config.TILE_SIZE * 3
        self.throw_timer = 0
        self.throw_interval = 2.0

    def _lakitu_ai(self):
        """Lakitu specific AI - fly around and throw projectiles."""
        # Fly at constant height
        self.y = lerp(self.y, self.fly_height, 0.02)

        # Move horizontally
        self.x += self.direction * self.speed * time.dt

        # Change direction occasionally
        if random.random() < 0.005:  # 0.5% chance per frame
            self.direction *= -1

        # Throw projectiles
        self.throw_timer += time.dt
        if self.throw_timer > self.throw_interval:
            self._throw_projectile()
            self.throw_timer = 0

    def _throw_projectile(self):
        """Throw a projectile (spiny egg)."""
        # Create projectile entity (would be implemented separately)
        pass
