"""Adaptive cosmic audio — music shifts with gesture energy."""

from __future__ import annotations

import math
import os
import random
import struct
import wave
from typing import Optional

import pygame

import config


def _generate_ambient_wav(path: str, duration: float = 4.0, base_freq: float = 110.0):
    """Procedurally generate a short ambient cosmic tone."""
    sample_rate = 22050
    n_samples = int(sample_rate * duration)
    os.makedirs(os.path.dirname(path), exist_ok=True)

    with wave.open(path, "w") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sample_rate)
        for i in range(n_samples):
            t = i / sample_rate
            # Layered cosmic drone
            val = (
                0.3 * math.sin(2 * math.pi * base_freq * t)
                + 0.2 * math.sin(2 * math.pi * base_freq * 1.5 * t + math.sin(t * 0.5))
                + 0.1 * math.sin(2 * math.pi * base_freq * 2.01 * t)
                + 0.05 * random.uniform(-1, 1)
            )
            sample = int(max(-32767, min(32767, val * 32767 * 0.5)))
            wf.writeframes(struct.pack("<h", sample))


class CosmicAudio:
    """Dynamic background audio that responds to gesture energy."""

    MOODS = ["calm", "energetic", "mysterious", "chaotic", "transcendent"]

    def __init__(self):
        self.enabled = config.MUSIC_ENABLED
        self.current_mood = "calm"
        self.energy_level = 0.0
        self._sounds = {}
        self._music_channel: Optional[pygame.mixer.Channel] = None
        self._initialized = False

    def initialize(self):
        if not self.enabled:
            return
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init(frequency=22050, size=-16, channels=2, buffer=512)

            assets = config.ASSETS_DIR
            os.makedirs(assets, exist_ok=True)

            mood_freqs = {
                "calm": 82.4,
                "energetic": 130.8,
                "mysterious": 98.0,
                "chaotic": 155.6,
                "transcendent": 65.4,
            }
            for mood, freq in mood_freqs.items():
                wav_path = os.path.join(assets, f"ambient_{mood}.wav")
                if not os.path.exists(wav_path):
                    _generate_ambient_wav(wav_path, duration=3.0, base_freq=freq)
                self._sounds[mood] = pygame.mixer.Sound(wav_path)

            self._initialized = True
            self.play_mood("calm")
        except Exception as e:
            print(f"[Audio] Disabled — {e}")
            self.enabled = False

    def play_mood(self, mood: str):
        if not self._initialized or mood not in self._sounds:
            return
        if mood == self.current_mood and self._music_channel and self._music_channel.get_busy():
            return
        self.current_mood = mood
        sound = self._sounds[mood]
        sound.set_volume(config.MUSIC_VOLUME)
        self._music_channel = sound.play(loops=-1)

    def update_from_gestures(self, gesture_name: str, hand_speed: float, entity_count: int):
        if not self.enabled:
            return

        self.energy_level = min(1.0, hand_speed / 1500.0)

        if gesture_name in ("pinch", "closed_fist") and hand_speed > 500:
            self.play_mood("chaotic")
        elif gesture_name in ("three_finger", "rotation"):
            self.play_mood("mysterious")
        elif gesture_name == "open_palm" and entity_count > 50:
            self.play_mood("transcendent")
        elif hand_speed > 800:
            self.play_mood("energetic")
        elif hand_speed < 100:
            self.play_mood("calm")

        if self._music_channel:
            vol = config.MUSIC_VOLUME * (0.5 + 0.5 * self.energy_level)
            self._music_channel.set_volume(vol)

    def play_sfx(self, event: str):
        if not self._initialized:
            return
        # Brief pitch-shifted blip for events
        try:
            freq_map = {
                "supernova": 200,
                "wormhole": 150,
                "explosion": 80,
                "spawn": 300,
            }
            freq = freq_map.get(event, 220)
            temp_path = os.path.join(config.ASSETS_DIR, "_sfx_temp.wav")
            _generate_ambient_wav(temp_path, duration=0.3, base_freq=freq)
            sfx = pygame.mixer.Sound(temp_path)
            sfx.set_volume(config.SFX_VOLUME)
            sfx.play()
        except Exception:
            pass
