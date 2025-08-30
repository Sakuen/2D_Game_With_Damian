"""
Player Character
Implements Mario-style player mechanics including jumping, running, and physics.
"""

from ursina import *
from enum import Enum
from config import Config
from systems.collision_system import CollisionType

class PlayerState(Enum):
    IDLE = "idle"
    RUNNING = "running"
    JUMPING = "jumping"
    FALLING = "falling"
    DEAD = "dead"

class Player(Entity):
    """Player character with Mario-like movement and physics."""

    def __init__(self, position=(0, 0, 0), collision_system=None):
        super().__init__(
            model='quad',
            scale=Config.PLAYER_SIZE,
            color=color.red,
            position=position,
            collider='box'
        )

        self.collision_system = collision_system

        # Movement properties
        self.speed = Config.PLAYER_SPEED
        self.jump_force = Config.PLAYER_JUMP_FORCE
        self.gravity = Config.PLAYER_GRAVITY

        # Physics properties
        self.velocity = Vec2(0, 0)
        self.max_fall_speed = Config.TERMINAL_VELOCITY
        self.friction = 0.8
        self.air_control = 0.3

        # State properties
        self.state = PlayerState.IDLE
        self.facing_right = True
        self.is_grounded = False
        self.can_jump = True
        self.jump_buffer_time = 0.1  # Coyote time
        self.jump_buffer = 0

        # Animation properties
        self.animation_timer = 0
        self.walk_cycle = 0

        # Power-up states
        self.power_level = 0  # 0 = small, 1 = big, 2 = fire
        self.invincible = False
        self.invincibility_timer = 0

    def update(self):
        """Update player physics and state."""
        self._handle_input()
        self._apply_physics()
        self._update_state()
        self._update_animation()
        self._handle_collisions()

    def _handle_input(self):
        """Handle player input for movement."""
        # Horizontal movement
        move_input = 0

        if held_keys['a'] or held_keys['left arrow']:
            move_input = -1
            self.facing_right = False
        elif held_keys['d'] or held_keys['right arrow']:
            move_input = 1
            self.facing_right = True

        # Apply movement
        if self.is_grounded:
            self.velocity.x = move_input * self.speed
        else:
            # Air control
            self.velocity.x += move_input * self.speed * self.air_control * time.dt
            # Limit air speed
            self.velocity.x = clamp(self.velocity.x, -self.speed, self.speed)

        # Jumping
        if (held_keys['space'] or held_keys['w'] or held_keys['up arrow']) and self.can_jump:
            if self.is_grounded or self.jump_buffer > 0:
                self._jump()
                self.jump_buffer = 0

        # Update jump buffer
        if self.is_grounded:
            self.jump_buffer = self.jump_buffer_time
        else:
            self.jump_buffer = max(0, self.jump_buffer - time.dt)

    def _jump(self):
        """Execute jump action."""
        self.velocity.y = self.jump_force
        self.is_grounded = False
        self.state = PlayerState.JUMPING
        # Add jump sound effect here later

    def _apply_physics(self):
        """Apply physics forces to the player."""
        # Apply gravity
        if not self.is_grounded:
            self.velocity.y -= self.gravity * time.dt
            # Limit fall speed
            self.velocity.y = max(self.velocity.y, -self.max_fall_speed)

        # Apply friction when grounded
        if self.is_grounded and abs(self.velocity.x) > 0:
            self.velocity.x *= self.friction
            # Stop very slow movement
            if abs(self.velocity.x) < 10:
                self.velocity.x = 0

        # Update position
        self.x += self.velocity.x * time.dt
        self.y += self.velocity.y * time.dt

    def _update_state(self):
        """Update player state based on current conditions."""
        # Update grounded state (will be improved with collision system)
        self._check_grounded()

        # Update movement state
        if not self.is_grounded:
            if self.velocity.y > 0:
                self.state = PlayerState.JUMPING
            else:
                self.state = PlayerState.FALLING
        elif abs(self.velocity.x) > 10:
            self.state = PlayerState.RUNNING
        else:
            self.state = PlayerState.IDLE

    def _check_grounded(self):
        """Check if player is grounded using collision system."""
        if not self.collision_system:
            return

        # Simple ground detection: check if player is close to any solid platform
        player_bottom = self.y - self.scale_y/2
        player_left = self.x - self.scale_x/2
        player_right = self.x + self.scale_x/2

        # Check for collisions with solid objects below
        for collider in self.collision_system.collision_boxes:
            if collider.collision_type == CollisionType.SOLID and collider.entity != self:
                # Check if player is standing on this platform
                platform_top = collider.bounds['top']
                platform_left = collider.bounds['left']
                platform_right = collider.bounds['right']

                # Player is grounded if:
                # 1. Player's bottom is very close to platform's top
                # 2. Player horizontally overlaps with platform
                if (abs(player_bottom - platform_top) < 2 and  # Within 2 units vertically
                    player_right > platform_left and player_left < platform_right):  # Horizontal overlap

                    was_grounded = self.is_grounded
                    self.is_grounded = True

                    # Landing detection
                    if self.is_grounded and not was_grounded and self.velocity.y < 0:
                        self.velocity.y = 0
                        self.can_jump = True
                    return

        # No ground found
        was_grounded = self.is_grounded
        self.is_grounded = False

    def _update_animation(self):
        """Update player animation based on state."""
        if self.state == PlayerState.RUNNING:
            self.animation_timer += time.dt
            if self.animation_timer > 0.1:  # Animation frame rate
                self.walk_cycle = (self.walk_cycle + 1) % 4
                self.animation_timer = 0
                # Update sprite frame (to be implemented with sprite system)

        # For now, keep scale positive to avoid rendering issues
        # Later we can implement proper sprite flipping with textures
        self.scale_x = abs(self.scale_x)

    def _handle_collisions(self):
        """Handle collisions with environment and entities using collision system."""
        if not self.collision_system:
            # Fallback to basic boundary checking if no collision system
            if self.x < -Config.WINDOW_WIDTH//2:
                self.x = -Config.WINDOW_WIDTH//2
                self.velocity.x = 0
            elif self.x > Config.WINDOW_WIDTH//2:
                self.x = Config.WINDOW_WIDTH//2
                self.velocity.x = 0
            return

        # Get player's collision box
        player_collider = None
        for collider in self.collision_system.collision_boxes:
            if collider.entity == self:
                player_collider = collider
                break

        if not player_collider:
            return

        # Check for collisions with solid objects
        for collider in self.collision_system.collision_boxes:
            if collider.collision_type == CollisionType.SOLID and collider.entity != self:
                # Check for overlap
                if (player_collider.bounds['right'] > collider.bounds['left'] and
                    player_collider.bounds['left'] < collider.bounds['right'] and
                    player_collider.bounds['top'] > collider.bounds['bottom'] and
                    player_collider.bounds['bottom'] < collider.bounds['top']):

                    # Calculate overlap
                    overlap_x = min(player_collider.bounds['right'] - collider.bounds['left'],
                                   collider.bounds['right'] - player_collider.bounds['left'])
                    overlap_y = min(player_collider.bounds['top'] - collider.bounds['bottom'],
                                   collider.bounds['top'] - player_collider.bounds['bottom'])

                    # Resolve collision based on smallest overlap
                    if overlap_x < overlap_y:
                        # Horizontal collision
                        if player_collider.position.x < collider.position.x:
                            # Player is to the left, move left
                            self.x -= overlap_x
                        else:
                            # Player is to the right, move right
                            self.x += overlap_x
                        self.velocity.x = 0
                    else:
                        # Vertical collision
                        if player_collider.position.y < collider.position.y:
                            # Player is below, move down (land on platform)
                            self.y -= overlap_y
                            self.velocity.y = 0
                            self.is_grounded = True
                            self.can_jump = True
                        else:
                            # Player is above, move up (hit ceiling)
                            self.y += overlap_y
                            self.velocity.y = 0

        # Screen boundary checking
        if self.x < -Config.WINDOW_WIDTH//2:
            self.x = -Config.WINDOW_WIDTH//2
            self.velocity.x = 0
        elif self.x > Config.WINDOW_WIDTH//2:
            self.x = Config.WINDOW_WIDTH//2
            self.velocity.x = 0

        # Fall death
        if self.y < -Config.WINDOW_HEIGHT//2 - 100:
            self.die()

    def take_damage(self):
        """Handle taking damage."""
        if self.invincible:
            return

        if self.power_level > 0:
            # Lose power-up
            self.power_level -= 1
            self._shrink()
            self._make_invincible(2.0)
        else:
            self.die()

    def _shrink(self):
        """Shrink player animation."""
        # Animation for shrinking (to be implemented)
        pass

    def _make_invincible(self, duration):
        """Make player invincible for a duration."""
        self.invincible = True
        self.invincibility_timer = duration

        # Visual effect for invincibility
        self.color = color.yellow

    def die(self):
        """Handle player death."""
        self.state = PlayerState.DEAD
        self.velocity = Vec2(0, 0)
        # Death animation (to be implemented)
        # Game over logic will be handled by game engine

    def collect_coin(self):
        """Handle collecting a coin."""
        # Coin collection logic (to be implemented)
        pass

    def power_up(self, power_type):
        """Handle power-up collection."""
        if power_type == "mushroom":
            if self.power_level == 0:
                self.power_level = 1
                self._grow()
        elif power_type == "fire_flower":
            if self.power_level >= 1:
                self.power_level = 2
                # Change appearance for fire power

    def _grow(self):
        """Grow player animation."""
        # Animation for growing (to be implemented)
        pass

    def reset(self, position=(0, 0, 0)):
        """Reset player to initial state."""
        self.position = position
        self.velocity = Vec2(0, 0)
        self.state = PlayerState.IDLE
        self.is_grounded = False
        self.power_level = 0
        self.invincible = False
        self.color = color.red
