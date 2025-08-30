"""
Collision Detection System
Handles collision detection between entities and the environment.
"""

from ursina import *
from enum import Enum
from config import Config

class CollisionType(Enum):
    SOLID = "solid"      # Blocks movement
    PLATFORM = "platform"  # Can jump through from below
    TRIGGER = "trigger"  # Triggers events without blocking
    DAMAGE = "damage"    # Causes damage
    COLLECTIBLE = "collectible"  # Can be collected

class CollisionBox:
    """Represents a collision box for an entity."""

    def __init__(self, entity, offset=(0, 0), size=None, collision_type=CollisionType.SOLID):
        self.entity = entity
        self.offset = Vec2(offset)
        self.size = Vec2(size) if size else Vec2(entity.scale_x, entity.scale_y)
        self.collision_type = collision_type
        self.enabled = True

    @property
    def position(self):
        """Get the world position of the collision box."""
        return Vec2(self.entity.x + self.offset.x, self.entity.y + self.offset.y)

    @property
    def bounds(self):
        """Get the bounds of the collision box (left, right, top, bottom)."""
        pos = self.position
        half_width = self.size.x / 2
        half_height = self.size.y / 2

        return {
            'left': pos.x - half_width,
            'right': pos.x + half_width,
            'top': pos.y + half_height,
            'bottom': pos.y - half_height
        }

class CollisionSystem:
    """Manages collision detection and resolution."""

    def __init__(self):
        self.collision_boxes = []
        self.static_colliders = []
        self.dynamic_colliders = []

    def add_collider(self, entity, offset=(0, 0), size=None, collision_type=CollisionType.SOLID, is_static=False):
        """Add a collision box for an entity."""
        collider = CollisionBox(entity, offset, size, collision_type)

        if is_static:
            self.static_colliders.append(collider)
        else:
            self.dynamic_colliders.append(collider)

        self.collision_boxes.append(collider)
        return collider

    def remove_collider(self, collider):
        """Remove a collision box."""
        if collider in self.collision_boxes:
            self.collision_boxes.remove(collider)
        if collider in self.static_colliders:
            self.static_colliders.remove(collider)
        if collider in self.dynamic_colliders:
            self.dynamic_colliders.remove(collider)

    def check_collision(self, collider_a, collider_b):
        """Check if two collision boxes are overlapping."""
        if not collider_a.enabled or not collider_b.enabled:
            return None

        bounds_a = collider_a.bounds
        bounds_b = collider_b.bounds

        # Check for overlap
        if (bounds_a['right'] > bounds_b['left'] and
            bounds_a['left'] < bounds_b['right'] and
            bounds_a['top'] > bounds_b['bottom'] and
            bounds_a['bottom'] < bounds_b['top']):

            # Calculate overlap amounts
            overlap_x = min(bounds_a['right'] - bounds_b['left'], bounds_b['right'] - bounds_a['left'])
            overlap_y = min(bounds_a['top'] - bounds_b['bottom'], bounds_b['top'] - bounds_a['bottom'])

            return {
                'overlap': Vec2(overlap_x, overlap_y),
                'direction': self._get_collision_direction(bounds_a, bounds_b),
                'collider_a': collider_a,
                'collider_b': collider_b
            }

        return None

    def _get_collision_direction(self, bounds_a, bounds_b):
        """Determine the primary direction of collision."""
        center_a = Vec2((bounds_a['left'] + bounds_a['right']) / 2,
                       (bounds_a['bottom'] + bounds_a['top']) / 2)
        center_b = Vec2((bounds_b['left'] + bounds_b['right']) / 2,
                       (bounds_b['bottom'] + bounds_b['top']) / 2)

        diff = center_b - center_a

        if abs(diff.x) > abs(diff.y):
            return 'right' if diff.x > 0 else 'left'
        else:
            return 'top' if diff.y > 0 else 'bottom'

    def resolve_collision(self, collision_info):
        """Resolve a collision by moving entities apart."""
        collider_a = collision_info['collider_a']
        collider_b = collision_info['collider_b']
        overlap = collision_info['overlap']
        direction = collision_info['direction']

        # Only resolve if one is solid
        if collider_a.collision_type == CollisionType.SOLID and collider_b.collision_type == CollisionType.SOLID:
            # Move the dynamic entity away from the collision
            if collider_a in self.dynamic_colliders and collider_b in self.static_colliders:
                self._resolve_solid_collision(collider_a, collider_b, overlap, direction)
            elif collider_b in self.dynamic_colliders and collider_a in self.static_colliders:
                self._resolve_solid_collision(collider_b, collider_a, overlap, direction)

    def _resolve_solid_collision(self, dynamic_collider, static_collider, overlap, direction):
        """Resolve collision between dynamic and static solid objects."""
        entity = dynamic_collider.entity

        # Move entity out of collision based on smallest overlap
        if overlap.x < overlap.y:
            # Horizontal collision
            if direction in ['left', 'right']:
                if direction == 'left':
                    entity.x -= overlap.x
                else:
                    entity.x += overlap.x
                # Stop horizontal velocity
                if hasattr(entity, 'velocity'):
                    entity.velocity.x = 0
        else:
            # Vertical collision
            if direction == 'bottom':
                entity.y -= overlap.y
                # Stop downward velocity and mark as grounded
                if hasattr(entity, 'velocity'):
                    entity.velocity.y = 0
                if hasattr(entity, 'is_grounded'):
                    entity.is_grounded = True
                if hasattr(entity, 'can_jump'):
                    entity.can_jump = True
            elif direction == 'top':
                entity.y += overlap.y
                # Stop upward velocity
                if hasattr(entity, 'velocity'):
                    entity.velocity.y = 0

    def check_entity_collisions(self, entity_collider):
        """Check collisions for a specific entity against all other colliders."""
        collisions = []

        for other_collider in self.collision_boxes:
            if other_collider != entity_collider:
                collision = self.check_collision(entity_collider, other_collider)
                if collision:
                    collisions.append(collision)

        return collisions

    def update(self):
        """Update collision system (resolve all current collisions)."""
        # Check and resolve collisions between dynamic entities and static entities
        for dynamic_collider in self.dynamic_colliders:
            for static_collider in self.static_colliders:
                collision = self.check_collision(dynamic_collider, static_collider)
                if collision:
                    self.resolve_collision(collision)

        # Check and resolve collisions between dynamic entities
        for i, collider_a in enumerate(self.dynamic_colliders):
            for collider_b in self.dynamic_colliders[i+1:]:
                collision = self.check_collision(collider_a, collider_b)
                if collision:
                    self.resolve_collision(collision)

    def raycast(self, start_pos, direction, distance, ignore=None):
        """Perform a raycast for collision detection."""
        if ignore is None:
            ignore = []

        direction = direction.normalized()
        end_pos = start_pos + direction * distance

        closest_hit = None
        closest_distance = float('inf')

        for collider in self.collision_boxes:
            if collider in ignore or not collider.enabled:
                continue

            # Simple ray-box intersection (can be improved)
            hit_info = self._ray_box_intersection(start_pos, end_pos, collider)
            if hit_info and hit_info['distance'] < closest_distance:
                closest_hit = hit_info
                closest_distance = hit_info['distance']

        return closest_hit

    def _ray_box_intersection(self, ray_start, ray_end, collider):
        """Check if a ray intersects a collision box."""
        bounds = collider.bounds

        # Simple AABB ray intersection
        # This is a basic implementation - could be improved with more accurate math

        ray_dir = ray_end - ray_start
        ray_dir_length = ray_dir.length()

        if ray_dir_length == 0:
            return None

        ray_dir = ray_dir / ray_dir_length

        # Check if ray starts inside box
        if (ray_start.x >= bounds['left'] and ray_start.x <= bounds['right'] and
            ray_start.y >= bounds['bottom'] and ray_start.y <= bounds['top']):
            return {
                'hit': True,
                'point': ray_start,
                'distance': 0,
                'normal': Vec2(0, 0),
                'collider': collider
            }

        # Find intersection points
        t_min = 0
        t_max = ray_dir_length

        # Check X axis
        if ray_dir.x != 0:
            t1 = (bounds['left'] - ray_start.x) / ray_dir.x
            t2 = (bounds['right'] - ray_start.x) / ray_dir.x

            t_min = max(t_min, min(t1, t2))
            t_max = min(t_max, max(t1, t2))
        else:
            # Ray is parallel to Y axis
            if ray_start.x < bounds['left'] or ray_start.x > bounds['right']:
                return None

        # Check Y axis
        if ray_dir.y != 0:
            t1 = (bounds['bottom'] - ray_start.y) / ray_dir.y
            t2 = (bounds['top'] - ray_start.y) / ray_dir.y

            t_min = max(t_min, min(t1, t2))
            t_max = min(t_max, max(t1, t2))
        else:
            # Ray is parallel to X axis
            if ray_start.y < bounds['bottom'] or ray_start.y > bounds['top']:
                return None

        if t_min > t_max:
            return None

        # Find hit point
        hit_distance = t_min
        hit_point = ray_start + ray_dir * hit_distance

        # Calculate normal (simplified)
        normal = Vec2(0, 0)
        if hit_point.x <= bounds['left'] + 0.1:
            normal.x = -1
        elif hit_point.x >= bounds['right'] - 0.1:
            normal.x = 1
        elif hit_point.y <= bounds['bottom'] + 0.1:
            normal.y = -1
        elif hit_point.y >= bounds['top'] - 0.1:
            normal.y = 1

        return {
            'hit': True,
            'point': hit_point,
            'distance': hit_distance,
            'normal': normal,
            'collider': collider
        }

    def clear(self):
        """Clear all collision boxes."""
        self.collision_boxes.clear()
        self.static_colliders.clear()
        self.dynamic_colliders.clear()
