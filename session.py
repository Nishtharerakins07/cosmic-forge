"""Record and replay gesture sessions."""

from __future__ import annotations

import json
import os
import time
from dataclasses import asdict, dataclass, field
from typing import List, Optional

import config


@dataclass
class SessionFrame:
    timestamp: float
    gestures: List[str]
    hand_positions: List[List[float]]
    entity_spawns: List[dict] = field(default_factory=list)
    special_events: List[str] = field(default_factory=list)


class SessionRecorder:
    """Records gesture sessions for replay."""

    def __init__(self):
        self.recording = False
        self.replaying = False
        self.frames: List[SessionFrame] = []
        self._replay_index = 0
        self._replay_start = 0.0
        self._record_start = 0.0
        self.session_name = ""

    def start_recording(self, name: str = ""):
        self.recording = True
        self.frames.clear()
        self._record_start = time.time()
        self.session_name = name or f"session_{int(self._record_start)}"

    def stop_recording(self) -> str:
        self.recording = False
        os.makedirs(config.SESSIONS_DIR, exist_ok=True)
        path = os.path.join(config.SESSIONS_DIR, f"{self.session_name}.json")
        data = {
            "name": self.session_name,
            "duration": time.time() - self._record_start,
            "frame_count": len(self.frames),
            "frames": [asdict(f) for f in self.frames],
        }
        with open(path, "w") as f:
            json.dump(data, f, indent=2)
        return path

    def record_frame(
        self,
        gestures: List[str],
        positions: List[tuple],
        spawns: Optional[List[dict]] = None,
        events: Optional[List[str]] = None,
    ):
        if not self.recording:
            return
        self.frames.append(
            SessionFrame(
                timestamp=time.time() - self._record_start,
                gestures=gestures,
                hand_positions=[[p[0], p[1]] for p in positions],
                entity_spawns=spawns or [],
                special_events=events or [],
            )
        )

    def load_session(self, path: str) -> bool:
        try:
            with open(path) as f:
                data = json.load(f)
            self.frames = [SessionFrame(**frame) for frame in data["frames"]]
            self.session_name = data.get("name", "replay")
            return True
        except Exception as e:
            print(f"[Session] Load failed: {e}")
            return False

    def start_replay(self):
        if not self.frames:
            return
        self.replaying = True
        self._replay_index = 0
        self._replay_start = time.time()

    def stop_replay(self):
        self.replaying = False

    def get_replay_frame(self) -> Optional[SessionFrame]:
        if not self.replaying or self._replay_index >= len(self.frames):
            self.replaying = False
            return None
        elapsed = time.time() - self._replay_start
        while (
            self._replay_index < len(self.frames) - 1
            and self.frames[self._replay_index + 1].timestamp <= elapsed
        ):
            self._replay_index += 1
        return self.frames[self._replay_index]
