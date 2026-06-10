"""Futuristic HUD — energy meter, FPS, gesture labels, cosmic stats."""

from __future__ import annotations

import math
import time
from typing import Dict, List, Optional, Tuple

import pygame

import config


class FuturisticHUD:
    """Sci-fi heads-up display overlay."""

    def __init__(self, screen_size: Tuple[int, int]):
        self.screen_w, self.screen_h = screen_size
        self._font_cache: dict = {}
        self._fps_history: List[float] = []
        self._scanline_offset = 0.0
        self._pulse = 0.0
        self.show_help = True
        self.notification = ""
        self._notification_time = 0.0

    def _get_font(self, size: int) -> pygame.font.Font:
        if size not in self._font_cache:
            try:
                self._font_cache[size] = pygame.font.SysFont("consolas", size)
            except Exception:
                self._font_cache[size] = pygame.font.Font(None, size)
        return self._font_cache[size]

    def notify(self, message: str, duration: float = 3.0):
        self.notification = message
        self._notification_time = time.time() + duration

    def draw(
        self,
        surface: pygame.Surface,
        fps: float,
        stats: dict,
        gesture_labels: List[str],
        hand_count: int,
        recording: bool = False,
        replaying: bool = False,
        voice_heard: str = "",
        special_event: str = "",
        dt: float = 0.016,
    ):
        self._pulse += dt * 3
        self._scanline_offset = (self._scanline_offset + dt * 30) % self.screen_h
        self._fps_history.append(fps)
        if len(self._fps_history) > 30:
            self._fps_history.pop(0)
        avg_fps = sum(self._fps_history) / len(self._fps_history)

        self._draw_scanlines(surface)
        self._draw_corner_brackets(surface)
        self._draw_title(surface)
        self._draw_fps(surface, avg_fps)
        self._draw_energy_meter(surface, stats.get("energy", 100))
        self._draw_gesture_panel(surface, gesture_labels, hand_count)
        self._draw_stats_panel(surface, stats)
        self._draw_gesture_guide(surface)
        self._draw_status_indicators(surface, recording, replaying, voice_heard, special_event)

        if self.notification and time.time() < self._notification_time:
            self._draw_notification(surface)

    def _draw_scanlines(self, surface: pygame.Surface):
        scan_surf = pygame.Surface((self.screen_w, self.screen_h), pygame.SRCALPHA)
        for y in range(0, self.screen_h, 4):
            alpha = 8 + int(4 * math.sin(y * 0.1 + self._pulse))
            pygame.draw.line(scan_surf, (0, 255, 220, alpha), (0, y), (self.screen_w, y))
        surface.blit(scan_surf, (0, 0))

    def _draw_corner_brackets(self, surface: pygame.Surface):
        color = config.COLORS["hud_cyan"]
        margin = 15
        bracket_len = 40
        corners = [
            [(margin, margin + bracket_len), (margin, margin), (margin + bracket_len, margin)],
            [(self.screen_w - margin - bracket_len, margin), (self.screen_w - margin, margin),
             (self.screen_w - margin, margin + bracket_len)],
            [(margin, self.screen_h - margin - bracket_len), (margin, self.screen_h - margin),
             (margin + bracket_len, self.screen_h - margin)],
            [(self.screen_w - margin, self.screen_h - margin - bracket_len),
             (self.screen_w - margin, self.screen_h - margin),
             (self.screen_w - margin - bracket_len, self.screen_h - margin)],
        ]
        for corner in corners:
            pygame.draw.lines(surface, color, False, corner, 2)

    def _draw_title(self, surface: pygame.Surface):
        font = self._get_font(28)
        title = "COSMIC GESTURE FORGE"
        pulse_alpha = int(180 + 75 * math.sin(self._pulse))
        text = font.render(title, True, config.COLORS["hud_cyan"])
        text.set_alpha(pulse_alpha)
        rect = text.get_rect(centerx=self.screen_w // 2, top=12)
        surface.blit(text, rect)

        sub_font = self._get_font(14)
        subtitle = sub_font.render("AI-POWERED UNIVERSE SIMULATOR", True, config.COLORS["hud_magenta"])
        subtitle.set_alpha(150)
        surface.blit(subtitle, subtitle.get_rect(centerx=self.screen_w // 2, top=42))

    def _draw_fps(self, surface: pygame.Surface, fps: float):
        font = self._get_font(16)
        color = config.COLORS["hud_cyan"] if fps > 50 else config.COLORS["hud_gold"]
        text = font.render(f"FPS {fps:.0f}", True, color)
        surface.blit(text, (self.screen_w - 100, 20))

    def _draw_energy_meter(self, surface: pygame.Surface, energy: float):
        x, y = 30, self.screen_h - 60
        bar_w, bar_h = 200, 12
        font = self._get_font(14)

        label = font.render("COSMIC ENERGY", True, config.COLORS["hud_cyan"])
        surface.blit(label, (x, y - 20))

        pygame.draw.rect(surface, (30, 30, 60), (x, y, bar_w, bar_h), border_radius=3)
        fill_w = int(bar_w * (energy / 100.0))
        if fill_w > 0:
            energy_color = (
                int(255 * (1 - energy / 100)),
                int(100 + energy * 1.5),
                int(200 + energy * 0.5),
            )
            pygame.draw.rect(surface, energy_color, (x, y, fill_w, bar_h), border_radius=3)

        glow = pygame.Surface((bar_w, bar_h + 4), pygame.SRCALPHA)
        pygame.draw.rect(glow, (*config.COLORS["hud_cyan"], 30), (0, 0, bar_w, bar_h + 4), border_radius=3)
        surface.blit(glow, (x, y - 2))

        val_text = font.render(f"{energy:.0f}%", True, config.COLORS["hud_gold"])
        surface.blit(val_text, (x + bar_w + 10, y - 2))

    def _draw_gesture_panel(self, surface: pygame.Surface, labels: List[str], hand_count: int):
        x = 30
        y = 80
        font = self._get_font(16)
        header = font.render(f"◈ GESTURES [{hand_count} hand(s)]", True, config.COLORS["hud_magenta"])
        surface.blit(header, (x, y))

        if labels:
            for i, label in enumerate(labels[:3]):
                display = label.replace("_", " ").upper()
                color = config.COLORS["hud_gold"]
                text = font.render(f"▸ {display}", True, color)
                glow_surf = font.render(f"▸ {display}", True, (*color, 80))
                surface.blit(text, (x + 10, y + 28 + i * 24))
        else:
            idle = font.render("▸ AWAITING GESTURES...", True, (100, 100, 140))
            surface.blit(idle, (x + 10, y + 28))

    def _draw_stats_panel(self, surface: pygame.Surface, stats: dict):
        x = self.screen_w - 250
        y = 80
        font = self._get_font(14)
        header = font.render("◈ COSMIC STATISTICS", True, config.COLORS["hud_cyan"])
        surface.blit(header, (x, y))

        lines = [
            f"Entities: {stats.get('entities', 0)}",
            f"Particles: {stats.get('particles', 0)}",
            f"Spawns: {stats.get('total_spawns', 0)}",
            f"Explosions: {stats.get('explosions', 0)}",
            f"Age: {stats.get('cosmic_age', 0):.1f}s",
            f"Combos: {stats.get('combos', 0)}",
        ]
        if stats.get("time_frozen"):
            lines.append("⏸ TIME FROZEN")

        type_counts = stats.get("type_counts", {})
        for name, count in sorted(type_counts.items()):
            if count > 0:
                lines.append(f"  {name}: {count}")

        for i, line in enumerate(lines[:12]):
            color = config.COLORS["hud_gold"] if i < 6 else (120, 140, 180)
            text = font.render(line, True, color)
            surface.blit(text, (x, y + 24 + i * 18))

    def _draw_gesture_guide(self, surface: pygame.Surface):
        if not self.show_help:
            return
        font = self._get_font(12)
        guides = [
            "✋ Open palm → Stars",
            "✊ Fist → Planets",
            "✌️ Two fingers → Comets",
            "🤏 Pinch → Black holes",
            "🤟 Three fingers → Nebulas",
            "🔄 Rotate → Spin galaxies",
            "⭕ Draw circle → Spiral galaxy",
            "△ Draw triangle → Pyramid",
            "✨ Fast swipe → Meteor shower",
        ]
        y = self.screen_h - 200
        for i, guide in enumerate(guides):
            text = font.render(guide, True, (80, 120, 160))
            text.set_alpha(140)
            surface.blit(text, (30, y + i * 16))

    def _draw_status_indicators(
        self,
        surface: pygame.Surface,
        recording: bool,
        replaying: bool,
        voice_heard: str,
        special_event: str,
    ):
        font = self._get_font(14)
        x = self.screen_w // 2 - 100
        y = self.screen_h - 30

        if recording:
            rec_text = font.render("● REC", True, (255, 50, 50))
            surface.blit(rec_text, (x, y))
        if replaying:
            rep_text = font.render("▶ REPLAY", True, config.COLORS["hud_gold"])
            surface.blit(rep_text, (x + 80, y))
        if voice_heard:
            voice_text = font.render(f'🎤 "{voice_heard[:30]}"', True, config.COLORS["hud_magenta"])
            surface.blit(voice_text, (x - 50, y - 20))
        if special_event:
            event_text = font.render(f"⚡ {special_event.upper()}", True, config.COLORS["hud_gold"])
            surface.blit(event_text, (self.screen_w // 2 - 80, 70))

    def _draw_notification(self, surface: pygame.Surface):
        font = self._get_font(20)
        text = font.render(self.notification, True, config.COLORS["hud_gold"])
        bg = pygame.Surface((text.get_width() + 40, text.get_height() + 20), pygame.SRCALPHA)
        pygame.draw.rect(bg, (10, 5, 30, 200), bg.get_rect(), border_radius=8)
        pygame.draw.rect(bg, (*config.COLORS["hud_cyan"], 100), bg.get_rect(), 2, border_radius=8)
        bg.blit(text, (20, 10))
        rect = bg.get_rect(center=(self.screen_w // 2, self.screen_h // 2 - 100))
        surface.blit(bg, rect)
