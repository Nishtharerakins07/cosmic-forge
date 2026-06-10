"""Detect drawn shapes from hand trails — circles, triangles, constellations."""

from __future__ import annotations

import math
import random
from dataclasses import dataclass
from enum import Enum
from typing import List, Optional, Tuple

import numpy as np

import config


class DrawnShape(Enum):
    NONE = "none"
    CIRCLE = "circle"
    TRIANGLE = "triangle"
    CONSTELLATION = "constellation"
    RANDOM_PATTERN = "random_pattern"


@dataclass
class ShapeResult:
    shape: DrawnShape
    center: Tuple[float, float]
    radius: float = 50.0
    points: List[Tuple[float, float]] = None
    confidence: float = 0.0

    def __post_init__(self):
        if self.points is None:
            self.points = []


def _circularity(points: np.ndarray) -> float:
    if len(points) < 10:
        return 0.0
    centroid = points.mean(axis=0)
    dists = np.linalg.norm(points - centroid, axis=1)
    if dists.mean() < 1:
        return 0.0
    return 1.0 - (dists.std() / (dists.mean() + 1e-6))


def _detect_triangle(points: List[Tuple[float, float]]) -> Optional[ShapeResult]:
    if len(points) < config.TRIANGLE_DRAW_MIN_POINTS:
        return None
    arr = np.array(points[-60:])
    if len(arr) < 15:
        return None

    # Simplify path to corners via angle changes
    corners = []
    for i in range(2, len(arr) - 2, 3):
        v1 = arr[i] - arr[i - 2]
        v2 = arr[i + 2] - arr[i]
        n1, n2 = np.linalg.norm(v1), np.linalg.norm(v2)
        if n1 < 1 or n2 < 1:
            continue
        cos_angle = np.dot(v1, v2) / (n1 * n2)
        if cos_angle < -0.3:
            corners.append(tuple(arr[i]))

    if len(corners) >= 3:
        # Take 3 most spread corners
        unique = []
        for c in corners:
            if not unique or min(math.hypot(c[0] - u[0], c[1] - u[1]) for u in unique) > 40:
                unique.append(c)
        if len(unique) >= 3:
            cx = sum(p[0] for p in unique[:3]) / 3
            cy = sum(p[1] for p in unique[:3]) / 3
            return ShapeResult(
                shape=DrawnShape.TRIANGLE,
                center=(cx, cy),
                points=unique[:3],
                confidence=0.75,
            )
    return None


def _detect_circle(points: List[Tuple[float, float]]) -> Optional[ShapeResult]:
    if len(points) < config.CIRCLE_DRAW_MIN_POINTS:
        return None
    arr = np.array(points[-80:])
    circ = _circularity(arr)
    if circ > 0.65:
        centroid = arr.mean(axis=0)
        radius = np.linalg.norm(arr - centroid, axis=1).mean()
        return ShapeResult(
            shape=DrawnShape.CIRCLE,
            center=(float(centroid[0]), float(centroid[1])),
            radius=float(radius),
            points=[tuple(p) for p in arr[::4]],
            confidence=circ,
        )
    return None


def _path_length(points: List[Tuple[float, float]]) -> float:
    total = 0.0
    for i in range(1, len(points)):
        total += math.hypot(
            points[i][0] - points[i - 1][0],
            points[i][1] - points[i - 1][1],
        )
    return total


class ShapeDetector:
    """Analyze hand movement trails to detect drawn shapes."""

    def __init__(self):
        self._last_detection_time = 0.0
        self._cooldown = 1.5

    def analyze_trail(
        self,
        trail: List[Tuple[float, float]],
        now: float,
    ) -> Optional[ShapeResult]:
        if len(trail) < config.CONSTELLATION_MIN_POINTS:
            return None
        if now - self._last_detection_time < self._cooldown:
            return None

        path_len = _path_length(trail)
        if path_len < 150:
            return None

        circle = _detect_circle(trail)
        if circle and circle.confidence > 0.7:
            self._last_detection_time = now
            return circle

        triangle = _detect_triangle(trail)
        if triangle:
            self._last_detection_time = now
            return triangle

        # Constellation: connected point pattern with pauses
        if len(trail) >= 20 and path_len > 200:
            sampled = trail[::max(1, len(trail) // 12)]
            if len(sampled) >= 5:
                self._last_detection_time = now
                return ShapeResult(
                    shape=DrawnShape.CONSTELLATION,
                    center=sampled[len(sampled) // 2],
                    points=sampled,
                    confidence=0.6,
                )

        # Random scribble → alien symbol
        if path_len > 300 and random.random() < 0.3:
            arr = np.array(trail[-50:])
            self._last_detection_time = now
            return ShapeResult(
                shape=DrawnShape.RANDOM_PATTERN,
                center=(float(arr[:, 0].mean()), float(arr[:, 1].mean())),
                points=[tuple(p) for p in arr[::3]],
                confidence=0.5,
            )

        return None

    def reset_trail_hint(self):
        self._last_detection_time = 0.0
