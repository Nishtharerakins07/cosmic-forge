"""Voice command recognition for cosmic control."""

from __future__ import annotations

import threading
from typing import Callable, Optional

import config


class VoiceController:
    """Background voice recognition for universe commands."""

    def __init__(self, on_command: Callable[[str], None]):
        self.on_command = on_command
        self.enabled = config.VOICE_ENABLED
        self._thread: Optional[threading.Thread] = None
        self._running = False
        self._recognizer = None
        self._microphone = None
        self.last_heard = ""
        self.commands_recognized = 0

    def start(self):
        if not self.enabled:
            return
        try:
            import speech_recognition as sr

            self._recognizer = sr.Recognizer()
            self._microphone = sr.Microphone()
            self._running = True
            self._thread = threading.Thread(target=self._listen_loop, daemon=True)
            self._thread.start()
        except Exception as e:
            print(f"[Voice] Disabled — {e}")
            self.enabled = False

    def _listen_loop(self):
        import speech_recognition as sr

        with self._microphone as source:
            self._recognizer.adjust_for_ambient_noise(source, duration=1)

        while self._running:
            try:
                with self._microphone as source:
                    audio = self._recognizer.listen(source, timeout=2, phrase_time_limit=4)
                text = self._recognizer.recognize_google(audio).lower()
                self.last_heard = text
                for phrase in config.VOICE_PHRASES:
                    if phrase in text:
                        self.commands_recognized += 1
                        self.on_command(phrase)
                        break
            except Exception:
                continue

    def stop(self):
        self._running = False
