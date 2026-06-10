#!/usr/bin/env python3
"""
Cosmic Gesture Forge — AI-Powered Universe Simulator
Create galaxies and bend space-time using hand gestures.

Controls:
  ESC / Q     — Quit
  S           — Screenshot
  R           — Toggle recording
  P           — Toggle replay
  H           — Toggle help overlay
  F           — Toggle fullscreen
  SPACE       — Unfreeze time
"""

from __future__ import annotations

import os
import sys
import time
from datetime import datetime

import cv2
import pygame

import config
from core.gestures import GestureDetector
from core.session import SessionRecorder
from core.universe import Universe
from core.voice import VoiceController
from ui.hud import FuturisticHUD


class CosmicGestureForge:
    """Main application — webcam gestures meet cosmic creation."""

    def __init__(self):
        pygame.init()
        flags = pygame.DOUBLEBUF | pygame.HWSURFACE
        if config.FULLSCREEN:
            flags |= pygame.FULLSCREEN

        self.screen = pygame.display.set_mode(
            (config.SCREEN_WIDTH, config.SCREEN_HEIGHT),
            flags,
        )
        pygame.display.set_caption("Cosmic Gesture Forge — Universe Simulator")
        self.clock = pygame.time.Clock()

        self.universe = Universe((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        self.universe.initialize()

        self.gesture_detector = GestureDetector()
        self.hud = FuturisticHUD((config.SCREEN_WIDTH, config.SCREEN_HEIGHT))
        self.recorder = SessionRecorder()

        self.camera = self._init_camera()
        self.running = True
        self.fullscreen = config.FULLSCREEN
        self.current_gesture_labels: list = []

        self.voice = VoiceController(on_command=self._on_voice_command)
        self.voice.start()

        self.hud.notify("Welcome, Cosmic Architect. Begin forging the universe.", 5.0)

    def _init_camera(self):
        cap = cv2.VideoCapture(config.CAMERA_INDEX)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, config.CAMERA_WIDTH)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, config.CAMERA_HEIGHT)
        if not cap.isOpened():
            print("[Warning] Webcam not found — running in demo mode (mouse spawns stars).")
            return None
        return cap

    def _on_voice_command(self, command: str):
        self.universe.handle_voice(command)
        self.hud.notify(f"Voice: {command}", 3.0)

    def _handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    self.running = False
                elif event.key == pygame.K_s:
                    self._take_screenshot()
                elif event.key == pygame.K_r:
                    self._toggle_recording()
                elif event.key == pygame.K_p:
                    self._toggle_replay()
                elif event.key == pygame.K_h:
                    self.hud.show_help = not self.hud.show_help
                elif event.key == pygame.K_f:
                    self._toggle_fullscreen()
                elif event.key == pygame.K_SPACE:
                    self.universe.physics.freeze_time(False)
                    self.hud.notify("Time resumed", 2.0)
                elif event.key == pygame.K_c:
                    self.universe.entities.clear()
                    self.hud.notify("Universe cleared", 2.0)

        # Demo mode: mouse click spawns stars
        if self.camera is None and pygame.mouse.get_pressed()[0]:
            mx, my = pygame.mouse.get_pos()
            from core.entities import EntityType

            self.universe._spawn_at(EntityType.STAR, mx, my)

    def _take_screenshot(self):
        os.makedirs(config.SCREENSHOTS_DIR, exist_ok=True)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(config.SCREENSHOTS_DIR, f"universe_{timestamp}.png")
        pygame.image.save(self.screen, path)
        self.hud.notify(f"Screenshot saved: {os.path.basename(path)}", 4.0)

    def _toggle_recording(self):
        if self.recorder.recording:
            path = self.recorder.stop_recording()
            self.hud.notify(f"Recording saved: {os.path.basename(path)}", 4.0)
        else:
            self.recorder.start_recording()
            self.hud.notify("Recording started", 2.0)

    def _toggle_replay(self):
        if self.recorder.replaying:
            self.recorder.stop_replay()
            self.hud.notify("Replay stopped", 2.0)
        elif self.recorder.frames:
            self.recorder.start_replay()
            self.hud.notify("Replaying session", 2.0)
        else:
            self.hud.notify("No session to replay — press R to record first", 3.0)

    def _toggle_fullscreen(self):
        self.fullscreen = not self.fullscreen
        if self.fullscreen:
            self.screen = pygame.display.set_mode(
                (0, 0), pygame.FULLSCREEN | pygame.DOUBLEBUF
            )
        else:
            self.screen = pygame.display.set_mode(
                (config.SCREEN_WIDTH, config.SCREEN_HEIGHT),
                pygame.DOUBLEBUF | pygame.HWSURFACE,
            )
        size = self.screen.get_size()
        self.universe.screen_w, self.universe.screen_h = size
        self.hud.screen_w, self.hud.screen_h = size

    def _process_gestures(self):
        hands = []
        camera_frame = None

        if self.camera is not None:
            ret, frame = self.camera.read()
            if ret:
                frame = cv2.flip(frame, 1)
                size = self.screen.get_size()
                camera_frame, hands = self.gesture_detector.process_frame(frame, size)

        self.current_gesture_labels = []
        for hand in hands:
            label = self.universe.handle_gesture(hand)
            if label:
                self.current_gesture_labels.append(label)

        if self.recorder.recording and hands:
            self.recorder.record_frame(
                gestures=[h.gesture.value for h in hands],
                positions=[h.screen_pos for h in hands],
            )

        return camera_frame

    def run(self):
        print("=" * 60)
        print("  COSMIC GESTURE FORGE — Universe Simulator")
        print("  Use hand gestures to create and manipulate the cosmos")
        print("=" * 60)

        while self.running:
            dt = self.clock.tick(config.FPS_TARGET) / 1000.0
            t = time.time()

            self._handle_input()
            camera_frame = self._process_gestures()

            # Update universe
            self.universe.update(dt)

            # Render
            self.universe.draw_background(self.screen, t)
            self.universe.draw_entities(self.screen, t)
            self.universe.particles.draw(
                self.screen,
                speed_color_shift=self.universe.speed_color_shift,
            )

            # Camera preview
            if camera_frame is not None and config.SHOW_CAMERA_PREVIEW:
                self._draw_camera_preview(camera_frame)

            # HUD
            fps = self.clock.get_fps()
            self.hud.draw(
                self.screen,
                fps=fps,
                stats=self.universe.get_stats(),
                gesture_labels=self.current_gesture_labels,
                hand_count=sum(1 for h in self.gesture_detector.get_all_states() if h.is_present),
                recording=self.recorder.recording,
                replaying=self.recorder.replaying,
                voice_heard=self.voice.last_heard,
                special_event=self.universe.last_special_event,
                dt=dt,
            )

            pygame.display.flip()

        self._cleanup()

    def _draw_camera_preview(self, frame):
        preview_w = int(config.CAMERA_WIDTH * config.PREVIEW_SCALE)
        preview_h = int(config.CAMERA_HEIGHT * config.PREVIEW_SCALE)
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        rgb = cv2.resize(rgb, (preview_w, preview_h))
        surf = pygame.surfarray.make_surface(rgb.swapaxes(0, 1))

        px, py = config.PREVIEW_POSITION
        # HUD frame around preview
        border_rect = pygame.Rect(px - 2, py - 2, preview_w + 4, preview_h + 4)
        pygame.draw.rect(self.screen, config.COLORS["hud_cyan"], border_rect, 2)
        self.screen.blit(surf, (px, py))

        label_font = pygame.font.SysFont("consolas", 12)
        label = label_font.render("WEBCAM", True, config.COLORS["hud_cyan"])
        self.screen.blit(label, (px, py + preview_h + 4))

    def _cleanup(self):
        self.voice.stop()
        self.gesture_detector.release()
        if self.camera is not None:
            self.camera.release()
        pygame.quit()
        print("\nThe cosmos rests. Until next time, Architect.")


def main():
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    app = CosmicGestureForge()
    app.run()


if __name__ == "__main__":
    main()
