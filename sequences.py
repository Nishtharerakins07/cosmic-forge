"""AI gesture sequence recognition — combos unlock hidden cosmic events."""

from __future__ import annotations

import time
from collections import deque
from dataclasses import dataclass, field
from enum import Enum
from typing import Deque, List, Optional, Tuple

import config
from core.gestures import GestureType


class SpecialEvent(Enum):
    NONE = "none"
    SUPERNOVA = "supernova"
    WORMHOLE = "wormhole"
    SPACETIME_DISTORTION = "spacetime_distortion"
    BIRTH_GALAXY = "birth_galaxy"
    DESTROY_GALAXY = "destroy_galaxy"
    FREEZE_TIME = "freeze_time"


@dataclass
class SequenceMatch:
    event: SpecialEvent
    confidence: float
    combo_name: str


class GestureSequenceAI:
    """Recognizes gesture sequences and combinations for hidden events."""

    def __init__(self, history_size: int = 20):
        self.history: Deque[Tuple[str, float]] = deque(maxlen=history_size)
        self._last_event_time = 0.0
        self._event_cooldown = 3.0
        self.unlocked_events: List[str] = []
        self.total_combos_found = 0

    def record_gesture(self, gesture: GestureType) -> Optional[SequenceMatch]:
        if gesture == GestureType.NONE:
            return None

        now = time.time()
        name = gesture.value
        self.history.append((name, now))

        if now - self._last_event_time < self._event_cooldown:
            return None

        # Check configured combos
        for combo, event_name in config.SPECIAL_COMBOS.items():
            if self._matches_combo(combo):
                event = SpecialEvent(event_name)
                self._last_event_time = now
                self.total_combos_found += 1
                self.unlocked_events.append(event_name)
                return SequenceMatch(
                    event=event,
                    confidence=0.9,
                    combo_name=" → ".join(combo),
                )

        # Dual-hand simultaneous combos
        recent = [g for g, _ in list(self.history)[-6:]]
        if recent.count("pinch") >= 2:
            self._last_event_time = now
            self.total_combos_found += 1
            return SequenceMatch(
                event=SpecialEvent.SPACETIME_DISTORTION,
                confidence=0.85,
                combo_name="dual_pinch",
            )

        if recent.count("open_palm") >= 3 and "closed_fist" in recent:
            self._last_event_time = now
            return SequenceMatch(
                event=SpecialEvent.SUPERNOVA,
                confidence=0.8,
                combo_name="palm_storm_fist",
            )

        return None

    def _matches_combo(self, combo: Tuple[str, ...]) -> bool:
        if len(self.history) < len(combo):
            return False
        recent = [g for g, _ in list(self.history)[-len(combo) :]]
        return recent == list(combo)

    def process_voice_command(self, command: str) -> Optional[SpecialEvent]:
        action = config.VOICE_PHRASES.get(command.lower().strip())
        if not action:
            return None
        try:
            return SpecialEvent(action)
        except ValueError:
            return None

    def get_recent_gestures(self, count: int = 5) -> List[str]:
        return [g for g, _ in list(self.history)[-count:]]

    def get_stats(self) -> dict:
        return {
            "combos_unlocked": self.total_combos_found,
            "events": self.unlocked_events[-5:],
            "history": self.get_recent_gestures(8),
        }
