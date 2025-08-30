"""
Physics System
Handles physics simulation including gravity, velocity, and forces.
"""

from ursina import *
from config import Config

class PhysicsBody:
    """Represents a physical body with mass, velocity, and forces."""

    def __init__(self, entity, mass=1.0, gravity_scale=1.0):
        self.entity = entity
        self.mass = mass
        self.gravity_scale = gravity_scale

        # Physics properties
        self.velocity = Vec2(0, 0)
        self.acceleration = Vec2(0, 0)
        self.forces = Vec2(0, 0)

        # Constraints
        self.max_velocity = Vec2(Config.PLAYER_SPEED * 2, Config.TERMINAL_VELOCITY)
        self.drag = Vec2(0.95, 0.99)  # Air resistance
        self.friction = 0.8  # Ground friction

        # State
        self.is_grounded = False
        self.is_kinematic = False  # If true, only moves via forces, not physics

    def add_force(self, force):
        """Add a force to the body."""
        self.forces += force

    def set_velocity(self, velocity):
        """Set the velocity directly."""
        self.velocity = Vec2(
            clamp(velocity.x, -self.max_velocity.x, self.max_velocity.x),
            clamp(velocity.y, -self.max_velocity.y, self.max_velocity.y)
        )

    def update(self, delta_time):
        """Update physics for this body."""
        if self.is_kinematic:
            return

        # Apply gravity
        gravity_force = Vec2(0, -Config.GRAVITY * self.gravity_scale * self.mass)
        self.forces += gravity_force

        # Calculate acceleration (F = ma)
        self.acceleration = self.forces / self.mass

        # Update velocity
        self.velocity += self.acceleration * delta_time

        # Apply drag (air resistance)
        self.velocity *= self.drag

        # Limit velocity
        self.velocity.x = clamp(self.velocity.x, -self.max_velocity.x, self.max_velocity.x)
        self.velocity.y = clamp(self.velocity.y, -self.max_velocity.y, self.max_velocity.y)

        # Apply friction if grounded
        if self.is_grounded:
            self.velocity.x *= self.friction

        # Stop very small velocities
        if abs(self.velocity.x) < 1:
            self.velocity.x = 0
        if abs(self.velocity.y) < 1 and self.is_grounded:
            self.velocity.y = 0

        # Update position
        self.entity.x += self.velocity.x * delta_time
        self.entity.y += self.velocity.y * delta_time

        # Reset forces for next frame
        self.forces = Vec2(0, 0)
        self.acceleration = Vec2(0, 0)

class PhysicsSystem:
    """Manages physics simulation for all physics bodies."""

    def __init__(self):
        self.bodies = []
        self.gravity = Vec2(0, -Config.GRAVITY)

    def add_body(self, entity, mass=1.0, gravity_scale=1.0):
        """Add a physics body for an entity."""
        body = PhysicsBody(entity, mass, gravity_scale)
        self.bodies.append(body)
        return body

    def remove_body(self, body):
        """Remove a physics body."""
        if body in self.bodies:
            self.bodies.remove(body)

    def update(self, delta_time):
        """Update all physics bodies."""
        for body in self.bodies:
            body.update(delta_time)

    def raycast(self, start_pos, direction, distance=100, ignore=None):
        """Perform a raycast through the physics world."""
        if ignore is None:
            ignore = []

        # Simple raycast implementation
        # In a more complex system, this would use spatial partitioning
        direction = direction.normalized()
        end_pos = start_pos + direction * distance

        closest_hit = None
        closest_distance = float('inf')

        for body in self.bodies:
            if body.entity in ignore:
                continue

            # Simple ray-entity intersection
            hit_info = self._ray_entity_intersection(start_pos, end_pos, body.entity)
            if hit_info and hit_info['distance'] < closest_distance:
                closest_hit = hit_info
                closest_distance = hit_info['distance']

        return closest_hit

    def _ray_entity_intersection(self, ray_start, ray_end, entity):
        """Check if a ray intersects an entity."""
        # Simple bounding box intersection
        entity_bounds = {
            'left': entity.x - entity.scale_x / 2,
            'right': entity.x + entity.scale_x / 2,
            'top': entity.y + entity.scale_y / 2,
            'bottom': entity.y - entity.scale_y / 2
        }

        ray_dir = ray_end - ray_start
        ray_dir_length = ray_dir.length()

        if ray_dir_length == 0:
            return None

        ray_dir = ray_dir / ray_dir_length

        # Check if ray starts inside entity
        if (ray_start.x >= entity_bounds['left'] and ray_start.x <= entity_bounds['right'] and
            ray_start.y >= entity_bounds['bottom'] and ray_start.y <= entity_bounds['top']):
            return {
                'hit': True,
                'point': ray_start,
                'distance': 0,
                'normal': Vec2(0, 0),
                'entity': entity
            }

        # Find intersection points
        t_min = 0
        t_max = ray_dir_length

        # Check X axis
        if ray_dir.x != 0:
            t1 = (entity_bounds['left'] - ray_start.x) / ray_dir.x
            t2 = (entity_bounds['right'] - ray_start.x) / ray_dir.x

            t_min = max(t_min, min(t1, t2))
            t_max = min(t_max, max(t1, t2))
        else:
            if ray_start.x < entity_bounds['left'] or ray_start.x > entity_bounds['right']:
                return None

        # Check Y axis
        if ray_dir.y != 0:
            t1 = (entity_bounds['bottom'] - ray_start.y) / ray_dir.y
            t2 = (entity_bounds['top'] - ray_start.y) / ray_dir.y

            t_min = max(t_min, min(t1, t2))
            t_max = min(t_max, max(t1, t2))
        else:
            if ray_start.y < entity_bounds['bottom'] or ray_start.y > entity_bounds['top']:
                return None

        if t_min > t_max:
            return None

        # Find hit point
        hit_distance = t_min
        hit_point = ray_start + ray_dir * hit_distance

        # Calculate normal
        normal = Vec2(0, 0)
        if hit_point.x <= entity_bounds['left'] + 0.1:
            normal.x = -1
        elif hit_point.x >= entity_bounds['right'] - 0.1:
            normal.x = 1
        elif hit_point.y <= entity_bounds['bottom'] + 0.1:
            normal.y = -1
        elif hit_point.y >= entity_bounds['top'] - 0.1:
            normal.y = 1

        return {
            'hit': True,
            'point': hit_point,
            'distance': hit_distance,
            'normal': normal,
            'entity': entity
        }

    def overlap_circle(self, center, radius, ignore=None):
        """Find all entities overlapping with a circle."""
        if ignore is None:
            ignore = []

        overlapping = []

        for body in self.bodies:
            if body.entity in ignore:
                continue

            # Simple circle-entity overlap
            entity_center = Vec2(body.entity.x, body.entity.y)
            distance = (entity_center - center).length()

            entity_radius = max(body.entity.scale_x, body.entity.scale_y) / 2

            if distance < radius + entity_radius:
                overlapping.append({
                    'entity': body.entity,
                    'distance': distance,
                    'body': body
                })

        return overlapping

    def apply_explosion_force(self, center, radius, force):
        """Apply explosion force to entities within radius."""
        overlapping = self.overlap_circle(center, radius)

        for overlap in overlapping:
            entity = overlap['entity']
            body = overlap['body']
            distance = overlap['distance']

            if distance == 0:
                continue

            # Calculate force direction and magnitude
            direction = (Vec2(entity.x, entity.y) - center).normalized()
            force_magnitude = force * (1 - distance / radius)  # Falloff with distance

            # Apply force
            body.add_force(direction * force_magnitude)

    def clear(self):
        """Clear all physics bodies."""
        self.bodies.clear()
