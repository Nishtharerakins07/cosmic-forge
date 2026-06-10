"""Physics engine — gravity, collisions, black hole absorption."""

from __future__ import annotations

import math
from typing import List, Tuple

import config
from core.entities import (
    BlackHole,
    CosmicEntity,
    EntityType,
    Planet,
    Star,
    Supernova,
)


class PhysicsEngine:
    """Handles gravitational attraction, merging, and collisions."""

    def __init__(self):
        self.time_frozen = False
        self.distortion_active = False
        self.distortion_center: Tuple[float, float] = (0, 0)
        self.collision_events: List[Tuple[float, float, float]] = []

    def update(self, entities: List[CosmicEntity], dt: float):
        if self.time_frozen:
            return

        self.collision_events.clear()
        alive = [e for e in entities if e.alive]

        # Gravity: stars attract nearby objects
        stars = [e for e in alive if e.entity_type == EntityType.STAR]
        for entity in alive:
            if entity.entity_type in (EntityType.BLACK_HOLE, EntityType.SUPERNOVA):
                continue
            for star in stars:
                if entity.id == star.id:
                    continue
                self._apply_gravity(entity, star, config.GRAVITY_STRENGTH)

        # Black holes absorb and pull
        black_holes = [e for e in alive if e.entity_type == EntityType.BLACK_HOLE]
        for bh in black_holes:
            for entity in alive:
                if entity.id == bh.id:
                    continue
                self._apply_gravity(entity, bh, config.BLACK_HOLE_PULL)
                dist = math.hypot(entity.x - bh.x, entity.y - bh.y)
                if dist < config.BLACK_HOLE_ABSORB_RADIUS:
                    entity.alive = False
                    bh.absorb_count += 1
                    bh.radius = min(60, bh.radius + 0.5)

        # Planet collisions → merge
        planets = [e for e in alive if e.entity_type == EntityType.PLANET and e.alive]
        merged_ids = set()
        for i, p1 in enumerate(planets):
            if p1.id in merged_ids:
                continue
            for p2 in planets[i + 1:]:
                if p2.id in merged_ids:
                    continue
                dist = math.hypot(p1.x - p2.x, p1.y - p2.y)
                threshold = (p1.radius + p2.radius) * 0.8
                if dist < threshold:
                    # Merge into larger planet
                    total_mass = p1.mass + p2.mass
                    p1.x = (p1.x * p1.mass + p2.x * p2.mass) / total_mass
                    p1.y = (p1.y * p1.mass + p2.y * p2.mass) / total_mass
                    p1.mass = total_mass
                    p1.radius = min(80, (p1.radius ** 3 + p2.radius ** 3) ** (1 / 3))
                    p1.vx = (p1.vx + p2.vx) / 2
                    p1.vy = (p1.vy + p2.vy) / 2
                    p2.alive = False
                    merged_ids.add(p2.id)
                    self.collision_events.append((p1.x, p1.y, p1.radius))

        # General collision detection for explosions
        for i, e1 in enumerate(alive):
            for e2 in alive[i + 1:]:
                if not e1.alive or not e2.alive:
                    continue
                if e1.entity_type == EntityType.COMET or e2.entity_type == EntityType.COMET:
                    dist = math.hypot(e1.x - e2.x, e1.y - e2.y)
                    if dist < (e1.radius + e2.radius) * 0.6:
                        cx = (e1.x + e2.x) / 2
                        cy = (e1.y + e2.y) / 2
                        self.collision_events.append((cx, cy, 20))
                        if e1.entity_type == EntityType.COMET:
                            e1.alive = False
                        if e2.entity_type == EntityType.COMET:
                            e2.alive = False

    def _apply_gravity(self, entity: CosmicEntity, source: CosmicEntity, strength: float):
        dx = source.x - entity.x
        dy = source.y - entity.y
        dist_sq = dx * dx + dy * dy + 50
        dist = math.sqrt(dist_sq)
        force = strength * source.mass / dist_sq
        entity.vx += (dx / dist) * force * 0.016
        entity.vy += (dy / dist) * force * 0.016

    def get_gravity_sources(self, entities: List[CosmicEntity]) -> List[Tuple[float, float, float]]:
        sources = []
        for e in entities:
            if e.alive and e.entity_type in (
                EntityType.STAR,
                EntityType.PLANET,
                EntityType.BLACK_HOLE,
            ):
                sources.append((e.x, e.y, e.mass))
        return sources

    def apply_spacetime_distortion(self, center: Tuple[float, float], duration: float = 5.0):
        self.distortion_active = True
        self.distortion_center = center

    def freeze_time(self, frozen: bool = True):
        self.time_frozen = frozen
