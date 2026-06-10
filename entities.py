"""Cosmic entities — stars, planets, comets, black holes, nebulas, galaxies."""

from __future__ import annotations

import math
import random
import time
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Tuple

import pygame

import config


class EntityType(Enum):
    STAR = "star"
    PLANET = "planet"
    COMET = "comet"
    BLACK_HOLE = "black_hole"
    NEBULA = "nebula"
    GALAXY = "galaxy"
    CONSTELLATION = "constellation"
    PYRAMID = "pyramid"
    ALIEN_SYMBOL = "alien_symbol"
    WORMHOLE = "wormhole"
    SUPERNOVA = "supernova"


@dataclass
class CosmicEntity(ABC):
    id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    x: float = 0.0
    y: float = 0.0
    vx: float = 0.0
    vy: float = 0.0
    mass: float = 1.0
    radius: float = 10.0
    rotation: float = 0.0
    rotation_speed: float = 0.0
    life: float = -1.0  # -1 = infinite
    entity_type: EntityType = EntityType.STAR
    color: Tuple[int, int, int] = (255, 255, 255)
    glow_intensity: float = 1.0
    alive: bool = True

    @abstractmethod
    def update(self, dt: float) -> None:
        pass

    @abstractmethod
    def draw(self, surface: pygame.Surface, t: float) -> None:
        pass


@dataclass
class Star(CosmicEntity):
    pulse_phase: float = 0.0
    particle_timer: float = 0.0

    def __post_init__(self):
        self.entity_type = EntityType.STAR
        self.mass = random.uniform(2, 8)
        self.radius = random.uniform(4, 12)
        self.color = config.COLORS["star_core"]
        self.glow_intensity = random.uniform(0.8, 1.5)

    def update(self, dt: float):
        self.pulse_phase += dt * 3
        self.particle_timer += dt
        self.rotation += self.rotation_speed * dt

    def draw(self, surface: pygame.Surface, t: float):
        pulse = 1.0 + 0.2 * math.sin(self.pulse_phase)
        r = int(self.radius * pulse)
        glow_r = r * 3

        glow = pygame.Surface((glow_r * 2, glow_r * 2), pygame.SRCALPHA)
        for i in range(3, 0, -1):
            alpha = 40 * i
            gr = glow_r * i // 3
            pygame.draw.circle(
                glow,
                (*config.COLORS["star_glow"], alpha),
                (glow_r, glow_r),
                gr,
            )
        surface.blit(glow, (int(self.x) - glow_r, int(self.y) - glow_r))

        pygame.draw.circle(surface, self.color, (int(self.x), int(self.y)), max(2, r))
        # Corona rays
        for i in range(6):
            angle = self.rotation + i * math.pi / 3
            x2 = self.x + math.cos(angle) * r * 2
            y2 = self.y + math.sin(angle) * r * 2
            pygame.draw.line(
                surface,
                (*config.COLORS["star_glow"], 100),
                (int(self.x), int(self.y)),
                (int(x2), int(y2)),
                1,
            )


@dataclass
class Planet(CosmicEntity):
    planet_style: int = 0
    has_ring: bool = False

    def __post_init__(self):
        self.entity_type = EntityType.PLANET
        self.mass = random.uniform(10, 30)
        self.radius = random.uniform(12, 35)
        styles = [
            config.COLORS["planet_earth"],
            config.COLORS["planet_mars"],
            config.COLORS["planet_gas"],
            (100, 200, 150),
            (180, 100, 220),
        ]
        self.color = random.choice(styles)
        self.planet_style = random.randint(0, 4)
        self.has_ring = random.random() < 0.3
        self.rotation_speed = random.uniform(-0.5, 0.5)

    def update(self, dt: float):
        self.x += self.vx * dt * 60
        self.y += self.vy * dt * 60
        self.rotation += self.rotation_speed * dt

    def draw(self, surface: pygame.Surface, t: float):
        r = int(self.radius)
        # Shadow gradient
        planet_surf = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
        pygame.draw.circle(planet_surf, self.color, (r, r), r)
        shadow_color = tuple(max(0, c - 60) for c in self.color)
        pygame.draw.circle(planet_surf, shadow_color, (r + r // 3, r), r // 2)
        # Highlight
        highlight = tuple(min(255, c + 40) for c in self.color)
        pygame.draw.circle(planet_surf, highlight, (r - r // 3, r - r // 3), r // 4)
        surface.blit(planet_surf, (int(self.x) - r, int(self.y) - r))

        if self.has_ring:
            ring_rect = pygame.Rect(int(self.x) - r * 1.5, int(self.y) - r // 3, r * 3, r // 2)
            pygame.draw.ellipse(surface, (200, 180, 140, 120), ring_rect, 2)


@dataclass
class Comet(CosmicEntity):
    trail_points: List[Tuple[float, float]] = field(default_factory=list)

    def __post_init__(self):
        self.entity_type = EntityType.COMET
        self.mass = 3.0
        self.radius = 8.0
        self.color = config.COLORS["comet_head"]
        angle = random.uniform(0, 2 * math.pi)
        speed = random.uniform(5, 12)
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed

    def update(self, dt: float):
        self.trail_points.append((self.x, self.y))
        if len(self.trail_points) > 40:
            self.trail_points.pop(0)
        self.x += self.vx * dt * 60
        self.y += self.vy * dt * 60

    def draw(self, surface: pygame.Surface, t: float):
        if len(self.trail_points) > 1:
            for i, (tx, ty) in enumerate(self.trail_points):
                alpha = int(255 * (i / len(self.trail_points)))
                tail_color = config.COLORS["comet_tail"]
                size = max(1, int(3 * (i / len(self.trail_points))))
                trail_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                pygame.draw.circle(
                    trail_surf,
                    (*tail_color, alpha),
                    (size, size),
                    size,
                )
                surface.blit(trail_surf, (int(tx) - size, int(ty) - size))

        head_glow = pygame.Surface((30, 30), pygame.SRCALPHA)
        pygame.draw.circle(head_glow, (*self.color, 180), (15, 15), 12)
        surface.blit(head_glow, (int(self.x) - 15, int(self.y) - 15))
        pygame.draw.circle(surface, (255, 255, 255), (int(self.x), int(self.y)), 4)


@dataclass
class BlackHole(CosmicEntity):
    absorb_count: int = 0
    pulse: float = 0.0

    def __post_init__(self):
        self.entity_type = EntityType.BLACK_HOLE
        self.mass = 100.0
        self.radius = 25.0
        self.color = config.COLORS["black_hole"]

    def update(self, dt: float):
        self.pulse += dt * 2
        self.rotation += 0.5 * dt

    def draw(self, surface: pygame.Surface, t: float):
        r = int(self.radius)
        pulse_r = r + int(5 * math.sin(self.pulse))

        # Accretion disk
        for i in range(3):
            ring_r = pulse_r + i * 8
            alpha = 150 - i * 40
            ring_color = (*config.COLORS["black_hole_ring"], alpha)
            ring_surf = pygame.Surface((ring_r * 2, ring_r * 2), pygame.SRCALPHA)
            pygame.draw.ellipse(
                ring_surf,
                ring_color,
                (0, ring_r // 3, ring_r * 2, ring_r // 2),
                2,
            )
            surface.blit(
                ring_surf,
                (int(self.x) - ring_r, int(self.y) - ring_r // 2),
            )

        # Event horizon
        pygame.draw.circle(surface, (0, 0, 0), (int(self.x), int(self.y)), r)
        pygame.draw.circle(surface, config.COLORS["black_hole_ring"], (int(self.x), int(self.y)), r, 2)

        # Lensing effect
        lens_r = r + 15
        lens_surf = pygame.Surface((lens_r * 2, lens_r * 2), pygame.SRCALPHA)
        pygame.draw.circle(lens_surf, (80, 40, 150, 30), (lens_r, lens_r), lens_r, 3)
        surface.blit(lens_surf, (int(self.x) - lens_r, int(self.y) - lens_r))


@dataclass
class Nebula(CosmicEntity):
    cloud_points: List[Tuple[float, float, Tuple[int, int, int]]] = field(default_factory=list)
    flow_phase: float = 0.0

    def __post_init__(self):
        self.entity_type = EntityType.NEBULA
        self.mass = 5.0
        self.radius = random.uniform(60, 120)
        colors = [
            config.COLORS["nebula_pink"],
            config.COLORS["nebula_blue"],
            config.COLORS["nebula_purple"],
        ]
        for _ in range(30):
            angle = random.uniform(0, 2 * math.pi)
            dist = random.uniform(0, self.radius)
            self.cloud_points.append((
                math.cos(angle) * dist,
                math.sin(angle) * dist,
                random.choice(colors),
            ))

    def update(self, dt: float):
        self.flow_phase += dt * 0.5
        self.rotation += 0.1 * dt

    def draw(self, surface: pygame.Surface, t: float):
        for i, (ox, oy, color) in enumerate(self.cloud_points):
            flow = math.sin(self.flow_phase + i * 0.3) * 10
            px = self.x + ox * math.cos(self.rotation) - oy * math.sin(self.rotation) + flow
            py = self.y + ox * math.sin(self.rotation) + oy * math.cos(self.rotation)
            size = random.randint(15, 35)
            neb_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            shifted = tuple(min(255, int(c + math.sin(t + i) * 30)) for c in color)
            pygame.draw.circle(neb_surf, (*shifted, 60), (size, size), size)
            surface.blit(neb_surf, (int(px) - size, int(py) - size))


@dataclass
class Galaxy(CosmicEntity):
    arm_count: int = 4
    stars_in_galaxy: List[Tuple[float, float, float]] = field(default_factory=list)

    def __post_init__(self):
        self.entity_type = EntityType.GALAXY
        self.mass = 50.0
        self.radius = random.uniform(80, 150)
        for _ in range(80):
            arm = random.randint(0, self.arm_count - 1)
            t = random.uniform(0, 3 * math.pi)
            r = t * 8 + random.uniform(-5, 5)
            angle = t + arm * (2 * math.pi / self.arm_count)
            self.stars_in_galaxy.append((
                math.cos(angle) * r,
                math.sin(angle) * r,
                random.uniform(1, 3),
            ))

    def update(self, dt: float):
        self.rotation += config.GALAXY_ROTATION_SPEED * dt * (1 + self.rotation_speed)

    def draw(self, surface: pygame.Surface, t: float):
        for sx, sy, size in self.stars_in_galaxy:
            rx = sx * math.cos(self.rotation) - sy * math.sin(self.rotation)
            ry = sx * math.sin(self.rotation) + sy * math.cos(self.rotation)
            px, py = int(self.x + rx), int(self.y + ry)
            brightness = int(150 + 100 * math.sin(t * 2 + sx * 0.1))
            color = (brightness, brightness - 20, 255)
            pygame.draw.circle(surface, color, (px, py), max(1, int(size)))

        # Core glow
        core_glow = pygame.Surface((60, 60), pygame.SRCALPHA)
        pygame.draw.circle(core_glow, (255, 220, 180, 100), (30, 30), 25)
        surface.blit(core_glow, (int(self.x) - 30, int(self.y) - 30))


@dataclass
class Constellation(CosmicEntity):
    star_points: List[Tuple[float, float]] = field(default_factory=list)

    def __post_init__(self):
        self.entity_type = EntityType.CONSTELLATION
        self.mass = 1.0
        self.radius = 50.0

    def update(self, dt: float):
        self.rotation += 0.05 * dt

    def draw(self, surface: pygame.Surface, t: float):
        if len(self.star_points) < 2:
            return
        transformed = []
        for px, py in self.star_points:
            dx, dy = px - self.x, py - self.y
            rx = dx * math.cos(self.rotation) - dy * math.sin(self.rotation)
            ry = dx * math.sin(self.rotation) + dy * math.cos(self.rotation)
            transformed.append((self.x + rx, self.y + ry))

        for i in range(len(transformed) - 1):
            pygame.draw.line(
                surface,
                (*config.COLORS["hud_cyan"], 120),
                (int(transformed[i][0]), int(transformed[i][1])),
                (int(transformed[i + 1][0]), int(transformed[i + 1][1])),
                1,
            )
        for tx, ty in transformed:
            pygame.draw.circle(surface, (255, 255, 255), (int(tx), int(ty)), 3)
            glow = pygame.Surface((12, 12), pygame.SRCALPHA)
            pygame.draw.circle(glow, (200, 220, 255, 80), (6, 6), 5)
            surface.blit(glow, (int(tx) - 6, int(ty) - 6))


@dataclass
class CosmicPyramid(CosmicEntity):
    vertices: List[Tuple[float, float]] = field(default_factory=list)

    def __post_init__(self):
        self.entity_type = EntityType.PYRAMID
        self.mass = 20.0
        self.radius = 40.0

    def update(self, dt: float):
        self.rotation += 0.3 * dt

    def draw(self, surface: pygame.Surface, t: float):
        if len(self.vertices) < 3:
            return
        apex = (self.x, self.y - self.radius)
        base = []
        for i, (vx, vy) in enumerate(self.vertices[:3]):
            angle = self.rotation + i * 2 * math.pi / 3
            bx = self.x + math.cos(angle) * self.radius * 0.8
            by = self.y + math.sin(angle) * self.radius * 0.5 + self.radius * 0.3
            base.append((bx, by))

        color = (180, 100, 255)
        edge_color = (255, 150, 255)
        for b in base:
            pygame.draw.line(surface, edge_color, apex, (int(b[0]), int(b[1])), 2)
        for i in range(3):
            p1 = base[i]
            p2 = base[(i + 1) % 3]
            pygame.draw.line(surface, color, (int(p1[0]), int(p1[1])), (int(p2[0]), int(p2[1])), 2)

        # Holographic fill
        fill_surf = pygame.Surface((int(self.radius * 2), int(self.radius * 2)), pygame.SRCALPHA)
        pts = [(apex[0] - self.x + self.radius, apex[1] - self.y + self.radius)] + [
            (b[0] - self.x + self.radius, b[1] - self.y + self.radius) for b in base
        ]
        if len(pts) >= 3:
            pygame.draw.polygon(fill_surf, (*color, 40), pts)
        surface.blit(fill_surf, (int(self.x) - self.radius, int(self.y) - self.radius))


@dataclass
class AlienSymbol(CosmicEntity):
    pattern_points: List[Tuple[float, float]] = field(default_factory=list)
    symbol_phase: float = 0.0

    def __post_init__(self):
        self.entity_type = EntityType.ALIEN_SYMBOL
        self.mass = 1.0
        self.radius = 30.0
        self.color = (0, 255, 180)

    def update(self, dt: float):
        self.symbol_phase += dt * 2

    def draw(self, surface: pygame.Surface, t: float):
        if not self.pattern_points:
            return
        pulse = 0.5 + 0.5 * math.sin(self.symbol_phase)
        for i, (px, py) in enumerate(self.pattern_points):
            dx, dy = px - self.x, py - self.y
            sx = self.x + dx * pulse
            sy = self.y + dy * pulse
            color = (
                int(self.color[0] * pulse),
                int(self.color[1]),
                int(self.color[2] * pulse),
            )
            pygame.draw.circle(surface, color, (int(sx), int(sy)), 2)
            if i > 0:
                prev = self.pattern_points[i - 1]
                pdx, pdy = prev[0] - self.x, prev[1] - self.y
                pygame.draw.line(
                    surface,
                    (*color, 150),
                    (int(self.x + pdx * pulse), int(self.y + pdy * pulse)),
                    (int(sx), int(sy)),
                    1,
                )


@dataclass
class Wormhole(CosmicEntity):
    age: float = 0.0

    def __post_init__(self):
        self.entity_type = EntityType.WORMHOLE
        self.mass = 200.0
        self.radius = 40.0
        self.life = 8.0

    def update(self, dt: float):
        self.age += dt
        self.rotation += 2.0 * dt
        if self.life > 0:
            self.life -= dt
            if self.life <= 0:
                self.alive = False

    def draw(self, surface: pygame.Surface, t: float):
        r = int(self.radius)
        for i in range(8):
            ring_r = r - i * 4
            if ring_r < 5:
                break
            alpha = 200 - i * 20
            angle_offset = self.rotation + i * 0.5
            color = config.COLORS["wormhole"]
            shifted = (
                int(color[0] * (0.5 + 0.5 * math.sin(angle_offset))),
                int(color[1] * (0.5 + 0.5 * math.cos(angle_offset))),
                int(color[2]),
            )
            ring_surf = pygame.Surface((ring_r * 2, ring_r * 2), pygame.SRCALPHA)
            pygame.draw.circle(ring_surf, (*shifted, alpha), (ring_r, ring_r), ring_r, 2)
            surface.blit(ring_surf, (int(self.x) - ring_r, int(self.y) - ring_r))


@dataclass
class Supernova(CosmicEntity):
    age: float = 0.0
    max_age: float = 3.0

    def __post_init__(self):
        self.entity_type = EntityType.SUPERNOVA
        self.mass = 500.0
        self.radius = 5.0
        self.life = self.max_age

    def update(self, dt: float):
        self.age += dt
        self.radius = 5 + self.age * 80
        if self.age >= self.max_age:
            self.alive = False

    def draw(self, surface: pygame.Surface, t: float):
        r = int(self.radius)
        alpha = max(0, int(255 * (1 - self.age / self.max_age)))
        for i in range(12):
            angle = i * math.pi / 6 + self.age * 3
            length = r * (0.8 + 0.2 * math.sin(t * 5 + i))
            x2 = self.x + math.cos(angle) * length
            y2 = self.y + math.sin(angle) * length
            color = (*config.COLORS["supernova"], alpha)
            pygame.draw.line(
                surface,
                color,
                (int(self.x), int(self.y)),
                (int(x2), int(y2)),
                3,
            )
        core = pygame.Surface((r, r), pygame.SRCALPHA)
        pygame.draw.circle(core, (255, 255, 255, alpha), (r // 2, r // 2), r // 2)
        surface.blit(core, (int(self.x) - r // 2, int(self.y) - r // 2))


def create_entity(entity_type: EntityType, x: float, y: float, **kwargs) -> CosmicEntity:
    """Factory for cosmic entities."""
    mapping = {
        EntityType.STAR: Star,
        EntityType.PLANET: Planet,
        EntityType.COMET: Comet,
        EntityType.BLACK_HOLE: BlackHole,
        EntityType.NEBULA: Nebula,
        EntityType.GALAXY: Galaxy,
        EntityType.CONSTELLATION: Constellation,
        EntityType.PYRAMID: CosmicPyramid,
        EntityType.ALIEN_SYMBOL: AlienSymbol,
        EntityType.WORMHOLE: Wormhole,
        EntityType.SUPERNOVA: Supernova,
    }
    cls = mapping.get(entity_type, Star)
    return cls(x=x, y=y, **kwargs)
