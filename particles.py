"""High-performance particle system for cosmic visual effects."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

import numpy as np
import pygame

import config


@dataclass
class Particle:
    x: float
    y: float
    vx: float
    vy: float
    life: float
    max_life: float
    size: float
    color: Tuple[int, int, int]
    glow: bool = True
    gravity_affected: bool = False
    absorbed: bool = False


class ParticleSystem:
    """Manages thousands of glowing cosmic particles."""

    def __init__(self, max_particles: int = config.MAX_PARTICLES):
        self.max_particles = max_particles
        self.particles: List[Particle] = []
        self._distortion_center: Optional[Tuple[float, float]] = None
        self._distortion_strength: float = 0.0

    def emit(
        self,
        x: float,
        y: float,
        count: int = 10,
        color: Tuple[int, int, int] = (255, 255, 200),
        speed_range: Tuple[float, float] = (1.0, 5.0),
        life_range: Tuple[float, float] = (0.5, 2.0),
        size_range: Tuple[float, float] = (1.0, 4.0),
        glow: bool = True,
        gravity_affected: bool = False,
        direction: Optional[Tuple[float, float]] = None,
    ):
        for _ in range(count):
            if len(self.particles) >= self.max_particles:
                self.particles.pop(0)
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(*speed_range)
            if direction:
                angle = math.atan2(direction[1], direction[0]) + random.uniform(-0.4, 0.4)
            self.particles.append(
                Particle(
                    x=x + random.uniform(-2, 2),
                    y=y + random.uniform(-2, 2),
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed,
                    life=random.uniform(*life_range),
                    max_life=life_range[1],
                    size=random.uniform(*size_range),
                    color=color,
                    glow=glow,
                    gravity_affected=gravity_affected,
                )
            )

    def emit_trail(self, x: float, y: float, color: Tuple[int, int, int], intensity: int = 3):
        self.emit(x, y, count=intensity, color=color, speed_range=(0.5, 2.0),
                  life_range=(0.2, 0.8), size_range=(1.0, 2.5))

    def emit_explosion(self, x: float, y: float, color: Tuple[int, int, int] = None, count: int = 80):
        color = color or config.COLORS["explosion"]
        self.emit(x, y, count=count, color=color, speed_range=(3.0, 15.0),
                  life_range=(0.4, 1.5), size_range=(2.0, 6.0))

    def emit_meteor_shower(self, origin: Tuple[float, float], count: int = 40):
        ox, oy = origin
        for _ in range(count):
            angle = random.uniform(-math.pi * 0.75, -math.pi * 0.25)
            speed = random.uniform(8, 20)
            if len(self.particles) >= self.max_particles:
                self.particles.pop(0)
            self.particles.append(
                Particle(
                    x=ox + random.uniform(-100, 100),
                    y=oy + random.uniform(-50, 50),
                    vx=math.cos(angle) * speed,
                    vy=math.sin(angle) * speed,
                    life=random.uniform(1.0, 3.0),
                    max_life=3.0,
                    size=random.uniform(2, 5),
                    color=random.choice([
                        (255, 200, 100),
                        (255, 150, 50),
                        (200, 100, 255),
                    ]),
                    glow=True,
                )
            )

    def set_distortion(self, center: Optional[Tuple[float, float]], strength: float = 0.0):
        self._distortion_center = center
        self._distortion_strength = strength

    def update(self, dt: float, gravity_sources: List[Tuple[float, float, float]] = None):
        gravity_sources = gravity_sources or []
        alive = []

        for p in self.particles:
            if p.absorbed:
                continue

            # Black hole distortion
            if self._distortion_center and self._distortion_strength > 0:
                dx = self._distortion_center[0] - p.x
                dy = self._distortion_center[1] - p.y
                dist = math.hypot(dx, dy) + 1
                if dist < 200:
                    pull = self._distortion_strength / (dist * 0.5)
                    p.vx += (dx / dist) * pull * dt
                    p.vy += (dy / dist) * pull * dt
                    # Spiral distortion
                    p.vx += -dy / dist * pull * 0.3 * dt
                    p.vy += dx / dist * pull * 0.3 * dt

            # Gravity from stars
            if p.gravity_affected:
                for gx, gy, mass in gravity_sources:
                    dx = gx - p.x
                    dy = gy - p.y
                    dist_sq = dx * dx + dy * dy + 100
                    force = mass / dist_sq * 500
                    p.vx += (dx / math.sqrt(dist_sq)) * force * dt
                    p.vy += (dy / math.sqrt(dist_sq)) * force * dt

            p.x += p.vx * dt * 60
            p.y += p.vy * dt * 60
            p.life -= dt

            if p.life > 0:
                alive.append(p)

        self.particles = alive[: self.max_particles]

    def draw(self, surface: pygame.Surface, speed_color_shift: float = 0.0):
        for p in self.particles:
            alpha = max(0, min(255, int(255 * (p.life / p.max_life))))
            r, g, b = p.color
            if speed_color_shift > 0:
                r = min(255, int(r + speed_color_shift * 50))
                g = min(255, int(g + speed_color_shift * 30))
            size = max(1, int(p.size * (p.life / p.max_life + 0.3)))

            if p.glow and size > 1:
                glow_surf = pygame.Surface((size * 4, size * 4), pygame.SRCALPHA)
                glow_color = (r, g, b, alpha // 3)
                pygame.draw.circle(glow_surf, glow_color, (size * 2, size * 2), size * 2)
                surface.blit(glow_surf, (int(p.x) - size * 2, int(p.y) - size * 2))

            color = (r, g, b, alpha)
            if size <= 3:
                surface.set_at((int(p.x), int(p.y)), (r, g, b))
            else:
                particle_surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
                pygame.draw.circle(particle_surf, color, (size, size), size)
                surface.blit(particle_surf, (int(p.x) - size, int(p.y) - size))

    def absorb_near(self, x: float, y: float, radius: float) -> int:
        absorbed = 0
        for p in self.particles:
            if math.hypot(p.x - x, p.y - y) < radius:
                p.absorbed = True
                absorbed += 1
        return absorbed

    def count(self) -> int:
        return len(self.particles)
