"""Universe manager — orchestrates entities, gestures, physics, and events."""

from __future__ import annotations

import math
import os
import random
import time
from typing import List, Optional, Tuple

import pygame

import config
from core.audio import CosmicAudio
from core.entities import (
    AlienSymbol,
    BlackHole,
    Comet,
    Constellation,
    CosmicEntity,
    CosmicPyramid,
    EntityType,
    Galaxy,
    Nebula,
    Planet,
    Star,
    Supernova,
    Wormhole,
    create_entity,
)
from core.gestures import GestureType, HandState
from core.particles import ParticleSystem
from core.physics import PhysicsEngine
from core.sequences import GestureSequenceAI, SpecialEvent
from core.shapes import DrawnShape, ShapeDetector, ShapeResult


class Universe:
    """The living cosmos — created and controlled by hand gestures."""

    def __init__(self, screen_size: Tuple[int, int]):
        self.screen_w, self.screen_h = screen_size
        self.entities: List[CosmicEntity] = []
        self.particles = ParticleSystem()
        self.physics = PhysicsEngine()
        self.sequences = GestureSequenceAI()
        self.shapes = ShapeDetector()
        self.audio = CosmicAudio()

        self.energy = 100.0
        self.max_energy = 100.0
        self.cosmic_age = 0.0
        self.total_spawns = 0
        self.total_explosions = 0
        self.active_gesture_labels: List[str] = []
        self.last_special_event = ""
        self.speed_color_shift = 0.0
        self._gesture_cooldowns: dict = {}
        self._bg_stars = self._generate_bg_stars(200)

    def _generate_bg_stars(self, count: int) -> List[Tuple[float, float, float]]:
        return [
            (
                random.uniform(0, self.screen_w),
                random.uniform(0, self.screen_h),
                random.uniform(0.3, 1.0),
            )
            for _ in range(count)
        ]

    def initialize(self):
        self.audio.initialize()
        os.makedirs(config.SCREENSHOTS_DIR, exist_ok=True)
        os.makedirs(config.SESSIONS_DIR, exist_ok=True)

    def _can_spawn(self, gesture_key: str, cooldown_ms: float = None) -> bool:
        now = time.time() * 1000
        cd = cooldown_ms or config.GESTURE_COOLDOWN_MS
        last = self._gesture_cooldowns.get(gesture_key, 0)
        if now - last < cd:
            return False
        self._gesture_cooldowns[gesture_key] = now
        return True

    def _spawn_at(self, entity_type: EntityType, x: float, y: float, **kwargs) -> Optional[CosmicEntity]:
        if len(self.entities) >= config.MAX_ENTITIES:
            return None
        entity = create_entity(entity_type, x, y, **kwargs)
        self.entities.append(entity)
        self.total_spawns += 1
        self.energy = max(0, self.energy - 2)
        self.audio.play_sfx("spawn")
        return entity

    def handle_gesture(self, hand: HandState) -> Optional[str]:
        if not hand.is_present:
            return None

        x, y = hand.screen_pos
        gesture = hand.gesture
        label = gesture.value

        # Energy recharge slowly
        self.energy = min(self.max_energy, self.energy + 0.05)

        # Speed-based color shift
        self.speed_color_shift = min(1.0, hand.speed / 2000.0)

        # Record for AI sequences
        match = self.sequences.record_gesture(gesture)
        if match:
            self._trigger_special_event(match.event, x, y)
            self.last_special_event = match.event.value
            return f"COMBO: {match.combo_name}"

        spawned = None

        if gesture == GestureType.OPEN_PALM and self._can_spawn("open_palm"):
            for _ in range(3):
                ox = x + random.uniform(-40, 40)
                oy = y + random.uniform(-40, 40)
                spawned = self._spawn_at(EntityType.STAR, ox, oy)

        elif gesture == GestureType.CLOSED_FIST and self._can_spawn("closed_fist"):
            spawned = self._spawn_at(EntityType.PLANET, x, y)

        elif gesture == GestureType.TWO_FINGER and self._can_spawn("two_finger"):
            spawned = self._spawn_at(EntityType.COMET, x, y)

        elif gesture == GestureType.PINCH and self._can_spawn("pinch", 800):
            spawned = self._spawn_at(EntityType.BLACK_HOLE, x, y)

        elif gesture == GestureType.THREE_FINGER and self._can_spawn("three_finger"):
            spawned = self._spawn_at(EntityType.NEBULA, x, y)

        elif gesture == GestureType.ROTATION:
            # Rotate nearest galaxy
            galaxies = [e for e in self.entities if e.entity_type == EntityType.GALAXY and e.alive]
            if galaxies:
                nearest = min(galaxies, key=lambda g: math.hypot(g.x - x, g.y - y))
                nearest.rotation_speed = hand.rotation_delta * 5

        elif gesture == GestureType.FAST_MOVE and self._can_spawn("fast_move", 600):
            self.particles.emit_meteor_shower((x, y), count=30)
            label = "meteor_shower"

        # Shape drawing from trail
        shape_result = self.shapes.analyze_trail(hand.trail, time.time())
        if shape_result:
            self._handle_drawn_shape(shape_result)

        self.active_gesture_labels = [label] if label != "none" else []
        self.audio.update_from_gestures(label, hand.speed, len(self.entities))

        return label if spawned or gesture != GestureType.NONE else None

    def _handle_drawn_shape(self, shape: ShapeResult):
        cx, cy = shape.center
        if shape.shape == DrawnShape.CIRCLE:
            galaxy = self._spawn_at(EntityType.GALAXY, cx, cy)
            if galaxy:
                galaxy.radius = shape.radius * 1.5
        elif shape.shape == DrawnShape.TRIANGLE:
            pyramid = CosmicPyramid(x=cx, y=cy, vertices=shape.points)
            self.entities.append(pyramid)
            self.total_spawns += 1
        elif shape.shape == DrawnShape.CONSTELLATION:
            constellation = Constellation(x=cx, y=cy, star_points=shape.points)
            self.entities.append(constellation)
            self.total_spawns += 1
        elif shape.shape == DrawnShape.RANDOM_PATTERN:
            symbol = AlienSymbol(x=cx, y=cy, pattern_points=shape.points)
            self.entities.append(symbol)
            self.total_spawns += 1

    def _trigger_special_event(self, event: SpecialEvent, x: float, y: float):
        if event == SpecialEvent.SUPERNOVA:
            self._spawn_at(EntityType.SUPERNOVA, x, y)
            self.particles.emit_explosion(x, y, count=150)
            self.audio.play_sfx("supernova")

        elif event == SpecialEvent.WORMHOLE:
            self._spawn_at(EntityType.WORMHOLE, x, y)
            self.audio.play_sfx("wormhole")

        elif event == SpecialEvent.SPACETIME_DISTORTION:
            self.physics.apply_spacetime_distortion((x, y))
            self.particles.set_distortion((x, y), strength=3.0)

        elif event == SpecialEvent.BIRTH_GALAXY:
            for i in range(3):
                angle = i * 2 * math.pi / 3
                gx = x + math.cos(angle) * 100
                gy = y + math.sin(angle) * 100
                self._spawn_at(EntityType.GALAXY, gx, gy)
            self.particles.emit_explosion(x, y, count=100)

        elif event == SpecialEvent.DESTROY_GALAXY:
            for e in self.entities:
                if e.entity_type == EntityType.GALAXY:
                    e.alive = False
                    self.particles.emit_explosion(e.x, e.y, count=60)

        elif event == SpecialEvent.FREEZE_TIME:
            self.physics.freeze_time(True)

    def handle_voice(self, command: str):
        event = self.sequences.process_voice_command(command)
        if event:
            cx, cy = self.screen_w / 2, self.screen_h / 2
            if event == SpecialEvent.FREEZE_TIME:
                self.physics.freeze_time(not self.physics.time_frozen)
            else:
                self._trigger_special_event(event, cx, cy)

    def update(self, dt: float):
        self.cosmic_age += dt

        # Update entities
        for entity in self.entities:
            if entity.alive:
                entity.update(dt)

        # Star particle emission
        for entity in self.entities:
            if isinstance(entity, Star) and entity.alive:
                if entity.particle_timer > 0.1:
                    entity.particle_timer = 0
                    self.particles.emit(
                        entity.x, entity.y, count=2,
                        color=config.COLORS["star_glow"],
                        speed_range=(0.5, 2.0),
                        life_range=(0.3, 1.0),
                        size_range=(1.0, 3.0),
                    )

        # Comet trails → particles
        for entity in self.entities:
            if isinstance(entity, Comet) and entity.alive and entity.trail_points:
                tx, ty = entity.trail_points[-1]
                self.particles.emit_trail(tx, ty, config.COLORS["comet_tail"], intensity=2)

        # Physics
        self.physics.update(self.entities, dt)

        # Collision explosions
        for cx, cy, radius in self.physics.collision_events:
            self.particles.emit_explosion(cx, cy, count=int(radius * 3))
            self.total_explosions += 1
            self.audio.play_sfx("explosion")

        # Black hole particle absorption
        for entity in self.entities:
            if isinstance(entity, BlackHole) and entity.alive:
                absorbed = self.particles.absorb_near(
                    entity.x, entity.y, config.BLACK_HOLE_ABSORB_RADIUS
                )
                if absorbed:
                    entity.absorb_count += absorbed
                self.particles.set_distortion((entity.x, entity.y), strength=2.0)

        # Particle physics
        gravity_sources = self.physics.get_gravity_sources(self.entities)
        self.particles.update(dt, gravity_sources)

        # Cull dead entities
        self.entities = [e for e in self.entities if e.alive]

        # Unfreeze time after distortion (auto)
        if self.physics.time_frozen and self.cosmic_age % 10 < dt:
            pass  # stays frozen until voice command toggles

    def draw_background(self, surface, t: float):
        surface.fill(config.COLORS["bg_deep"])

        # Nebula gradient wash
        for i in range(3):
            nx = self.screen_w * (0.2 + 0.3 * i) + math.sin(t * 0.1 + i) * 50
            ny = self.screen_h * 0.3 + math.cos(t * 0.15 + i) * 30
            neb = pygame.Surface((300, 300), pygame.SRCALPHA)
            color = (*config.COLORS["bg_nebula"], 15)
            pygame.draw.circle(neb, color, (150, 150), 150)
            surface.blit(neb, (int(nx) - 150, int(ny) - 150))

        for sx, sy, brightness in self._bg_stars:
            twinkle = brightness * (0.7 + 0.3 * math.sin(t * 3 + sx * 0.01))
            c = int(200 * twinkle)
            surface.set_at((int(sx), int(sy)), (c, c, min(255, c + 30)))

    def draw_entities(self, surface, t: float):
        # Sort by type for proper layering
        layer_order = [
            EntityType.NEBULA,
            EntityType.GALAXY,
            EntityType.CONSTELLATION,
            EntityType.PLANET,
            EntityType.STAR,
            EntityType.COMET,
            EntityType.PYRAMID,
            EntityType.ALIEN_SYMBOL,
            EntityType.BLACK_HOLE,
            EntityType.WORMHOLE,
            EntityType.SUPERNOVA,
        ]
        for etype in layer_order:
            for entity in self.entities:
                if entity.entity_type == etype and entity.alive:
                    entity.draw(surface, t)

    def get_stats(self) -> dict:
        type_counts = {}
        for e in self.entities:
            name = e.entity_type.value
            type_counts[name] = type_counts.get(name, 0) + 1
        return {
            "entities": len(self.entities),
            "particles": self.particles.count(),
            "total_spawns": self.total_spawns,
            "explosions": self.total_explosions,
            "cosmic_age": self.cosmic_age,
            "energy": self.energy,
            "type_counts": type_counts,
            "combos": self.sequences.total_combos_found,
            "time_frozen": self.physics.time_frozen,
        }
