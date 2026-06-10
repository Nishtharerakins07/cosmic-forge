"""Hand gesture detection using MediaPipe."""

from __future__ import annotations

import math
import time
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Optional, Tuple

import cv2
import mediapipe as mp
import numpy as np

import config


class GestureType(Enum):
    NONE = "none"
    OPEN_PALM = "open_palm"
    CLOSED_FIST = "closed_fist"
    TWO_FINGER = "two_finger"
    PINCH = "pinch"
    THREE_FINGER = "three_finger"
    ROTATION = "rotation"
    FAST_MOVE = "fast_move"


@dataclass
class HandState:
    """Tracked state for a single hand."""

    hand_id: int
    label: str  # "Left" or "Right"
    gesture: GestureType = GestureType.NONE
    position: Tuple[float, float] = (0.0, 0.0)
    screen_pos: Tuple[float, float] = (0.0, 0.0)
    velocity: Tuple[float, float] = (0.0, 0.0)
    speed: float = 0.0
    rotation: float = 0.0
    rotation_delta: float = 0.0
    finger_tips: List[Tuple[float, float]] = field(default_factory=list)
    trail: List[Tuple[float, float]] = field(default_factory=list)
    landmarks: Optional[np.ndarray] = None
    pinch_strength: float = 0.0
    is_present: bool = False


def _distance(a: Tuple[float, float], b: Tuple[float, float]) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _finger_extended(landmarks, tip_idx: int, pip_idx: int, mcp_idx: int) -> bool:
    tip = landmarks[tip_idx]
    pip = landmarks[pip_idx]
    mcp = landmarks[mcp_idx]
    return tip.y < pip.y < mcp.y if tip.y < mcp.y else tip.y < pip.y


class GestureDetector:
    """Real-time dual-hand gesture tracking via MediaPipe."""

    FINGER_TIPS = [4, 8, 12, 16, 20]
    FINGER_PIPS = [3, 6, 10, 14, 18]
    FINGER_MCPS = [2, 5, 9, 13, 17]

    def __init__(self):
        self.mp_hands = mp.solutions.hands
        self.hands = self.mp_hands.Hands(
            max_num_hands=config.MAX_NUM_HANDS,
            min_detection_confidence=config.MIN_DETECTION_CONFIDENCE,
            min_tracking_confidence=config.MIN_TRACKING_CONFIDENCE,
        )
        self.mp_draw = mp.solutions.drawing_utils
        self.hand_states: List[HandState] = [
            HandState(hand_id=0, label="Left"),
            HandState(hand_id=1, label="Right"),
        ]
        self._prev_positions: dict = {}
        self._prev_rotations: dict = {}
        self._last_gesture_time: dict = {}
        self._trail_max = 120

    def _classify_gesture(self, landmarks, handedness: str) -> GestureType:
        lm = landmarks.landmark
        wrist = (lm[0].x, lm[0].y)

        # Thumb extended (special case)
        thumb_tip = (lm[4].x, lm[4].y)
        thumb_ip = (lm[3].x, lm[3].y)
        thumb_extended = _distance(thumb_tip, wrist) > _distance(thumb_ip, wrist) * 1.1

        fingers_up = []
        for tip, pip, mcp in zip(self.FINGER_TIPS[1:], self.FINGER_PIPS[1:], self.FINGER_MCPS[1:]):
            fingers_up.append(_finger_extended(lm, tip, pip, mcp))

        index_tip = (lm[8].x, lm[8].y)
        thumb_tip_pos = (lm[4].x, lm[4].y)
        pinch_dist = _distance(index_tip, thumb_tip_pos)
        pinch_strength = max(0.0, 1.0 - pinch_dist * 12)

        if pinch_dist < 0.05:
            return GestureType.PINCH

        extended_count = sum(fingers_up)
        if extended_count == 0 or (extended_count == 1 and not fingers_up[0]):
            return GestureType.CLOSED_FIST
        if fingers_up[0] and fingers_up[1] and not fingers_up[2] and not fingers_up[3]:
            return GestureType.TWO_FINGER
        if fingers_up[0] and fingers_up[1] and fingers_up[2] and not fingers_up[3]:
            return GestureType.THREE_FINGER
        if extended_count >= 4:
            return GestureType.OPEN_PALM

        return GestureType.NONE

    def _compute_rotation(self, landmarks) -> float:
        lm = landmarks.landmark
        wrist = (lm[0].x, lm[0].y)
        middle_mcp = (lm[9].x, lm[9].y)
        return math.atan2(middle_mcp[1] - wrist[1], middle_mcp[0] - wrist[0])

    def process_frame(
        self,
        frame: np.ndarray,
        screen_size: Tuple[int, int],
    ) -> Tuple[np.ndarray, List[HandState]]:
        """Process webcam frame and return annotated frame + hand states."""
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = self.hands.process(rgb)
        h, w = frame.shape[:2]
        sw, sh = screen_size
        now = time.time()

        for state in self.hand_states:
            state.is_present = False

        if results.multi_hand_landmarks and results.multi_handedness:
            for idx, (hand_lm, handedness) in enumerate(
                zip(results.multi_hand_landmarks, results.multi_handedness)
            ):
                if idx >= config.MAX_NUM_HANDS:
                    break

                label = handedness.classification[0].label
                state = self.hand_states[idx]
                state.is_present = True
                state.label = label

                lm = hand_lm.landmark
                palm = (lm[9].x, lm[9].y)
                state.position = palm
                state.screen_pos = (palm[0] * sw, palm[1] * sh)

                state.finger_tips = [(lm[i].x * sw, lm[i].y * sh) for i in self.FINGER_TIPS]
                state.landmarks = np.array([(p.x, p.y, p.z) for p in lm])

                # Velocity
                key = idx
                if key in self._prev_positions:
                    dt = max(now - self._prev_positions[key][2], 0.001)
                    dx = (palm[0] - self._prev_positions[key][0]) / dt
                    dy = (palm[1] - self._prev_positions[key][1]) / dt
                    state.velocity = (dx * sw, dy * sh)
                    state.speed = math.hypot(state.velocity[0], state.velocity[1])
                self._prev_positions[key] = (palm[0], palm[1], now)

                # Rotation
                rot = self._compute_rotation(hand_lm)
                if key in self._prev_rotations:
                    delta = rot - self._prev_rotations[key]
                    if delta > math.pi:
                        delta -= 2 * math.pi
                    elif delta < -math.pi:
                        delta += 2 * math.pi
                    state.rotation = rot
                    state.rotation_delta = delta
                else:
                    state.rotation = rot
                    state.rotation_delta = 0.0
                self._prev_rotations[key] = rot

                # Gesture classification
                gesture = self._classify_gesture(hand_lm, label)
                if state.speed > config.FAST_HAND_SPEED_THRESHOLD:
                    gesture = GestureType.FAST_MOVE
                elif abs(state.rotation_delta) > 0.15:
                    gesture = GestureType.ROTATION

                state.gesture = gesture

                # Trail for shape drawing
                state.trail.append(state.screen_pos)
                if len(state.trail) > self._trail_max:
                    state.trail.pop(0)

                # Pinch strength
                index_tip = (lm[8].x, lm[8].y)
                thumb_tip = (lm[4].x, lm[4].y)
                state.pinch_strength = max(0.0, 1.0 - _distance(index_tip, thumb_tip) * 10)

                # Draw landmarks
                self.mp_draw.draw_landmarks(
                    frame,
                    hand_lm,
                    self.mp_hands.HAND_CONNECTIONS,
                    self.mp_draw.DrawingSpec(color=(0, 255, 200), thickness=2, circle_radius=3),
                    self.mp_draw.DrawingSpec(color=(200, 0, 255), thickness=2),
                )

        return frame, [s for s in self.hand_states if s.is_present]

    def get_all_states(self) -> List[HandState]:
        return self.hand_states

    def release(self):
        self.hands.close()
