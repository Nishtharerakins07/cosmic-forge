"""Cosmic Gesture Forge — global configuration."""

import os

# Display
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720
FPS_TARGET = 60
FULLSCREEN = False

# Webcam
CAMERA_INDEX = 0
CAMERA_WIDTH = 640
CAMERA_HEIGHT = 480
SHOW_CAMERA_PREVIEW = True
PREVIEW_SCALE = 0.25
PREVIEW_POSITION = (10, 10)

# MediaPipe
MAX_NUM_HANDS = 2
MIN_DETECTION_CONFIDENCE = 0.7
MIN_TRACKING_CONFIDENCE = 0.6

# Physics
GRAVITY_STRENGTH = 120.0
BLACK_HOLE_PULL = 800.0
BLACK_HOLE_ABSORB_RADIUS = 40.0
COLLISION_MERGE_THRESHOLD = 25.0
GALAXY_ROTATION_SPEED = 0.02
MAX_ENTITIES = 500
MAX_PARTICLES = 8000

# Gestures
GESTURE_COOLDOWN_MS = 300
FAST_HAND_SPEED_THRESHOLD = 800.0
CIRCLE_DRAW_MIN_POINTS = 20
TRIANGLE_DRAW_MIN_POINTS = 15
CONSTELLATION_MIN_POINTS = 8

# Colors (cosmic palette)
COLORS = {
    "bg_deep": (5, 2, 20),
    "bg_nebula": (15, 5, 40),
    "star_core": (255, 255, 200),
    "star_glow": (255, 220, 100),
    "planet_earth": (60, 120, 200),
    "planet_mars": (200, 80, 50),
    "planet_gas": (220, 180, 120),
    "comet_head": (180, 220, 255),
    "comet_tail": (100, 150, 255),
    "black_hole": (10, 0, 30),
    "black_hole_ring": (120, 50, 200),
    "nebula_pink": (255, 80, 180),
    "nebula_blue": (80, 120, 255),
    "nebula_purple": (160, 60, 255),
    "galaxy_arm": (200, 180, 255),
    "hud_cyan": (0, 255, 220),
    "hud_magenta": (255, 0, 180),
    "hud_gold": (255, 200, 50),
    "explosion": (255, 150, 50),
    "wormhole": (100, 255, 200),
    "supernova": (255, 100, 50),
}

# Paths
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
SCREENSHOTS_DIR = os.path.join(OUTPUT_DIR, "screenshots")
SESSIONS_DIR = os.path.join(OUTPUT_DIR, "sessions")
ASSETS_DIR = os.path.join(BASE_DIR, "assets")

# Audio
MUSIC_ENABLED = True
MUSIC_VOLUME = 0.4
SFX_VOLUME = 0.6

# Voice
VOICE_ENABLED = True
VOICE_PHRASES = {
    "create universe": "birth_galaxy",
    "destroy galaxy": "destroy_galaxy",
    "freeze time": "freeze_time",
    "supernova": "supernova",
    "wormhole": "wormhole",
}

# Special event combos (gesture sequence names)
SPECIAL_COMBOS = {
    ("open_palm", "open_palm", "closed_fist"): "supernova",
    ("pinch", "two_finger", "open_palm"): "wormhole",
    ("three_finger", "pinch", "three_finger"): "spacetime_distortion",
    ("open_palm", "three_finger", "open_palm", "closed_fist"): "birth_galaxy",
}
