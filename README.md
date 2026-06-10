# Cosmic Gesture Forge

**AI-Powered Universe Simulator** — create galaxies, spawn stars, and bend space-time using only your hands.

> *Built an AI-powered Universe Simulator where I create galaxies and bend space-time using hand gestures.*

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8+-green)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Hand_Tracking-orange)
![Pygame](https://img.shields.io/badge/Pygame-2.5+-purple)

## Overview

Cosmic Gesture Forge is a real-time interactive space environment where webcam hand gestures become cosmic creation tools. Dual-hand tracking, particle physics, procedural generation, and gesture-sequence AI combine into a portfolio-grade demo spanning computer vision, graphics, and physics.

## Features

### Gesture Controls
| Gesture | Action |
|---------|--------|
| Open palm | Spawn glowing stars |
| Closed fist | Create planets |
| Two fingers | Launch comets with particle trails |
| Pinch | Generate black holes (distort & absorb particles) |
| Three fingers | Create animated nebula clouds |
| Hand rotation | Spin nearby galaxies |
| Fast swipe | Trigger meteor showers |

### Shape Drawing (air drawing)
| Pattern | Result |
|---------|--------|
| Circle | Spiral galaxy |
| Triangle | Cosmic pyramid |
| Connected points | Constellation |
| Random scribble | Procedural alien symbols |

### Special Combos (AI Sequence Recognition)
| Sequence | Event |
|----------|-------|
| Palm → Palm → Fist | Supernova explosion |
| Pinch → Two finger → Palm | Wormhole |
| Three → Pinch → Three | Space-time distortion |
| Palm → Three → Palm → Fist | Birth of a galaxy |

### Voice Commands
- *"Create universe"* — Birth a galaxy cluster
- *"Destroy galaxy"* — Annihilate all galaxies
- *"Freeze time"* — Toggle time freeze

### Physics
- Stars exert gravitational pull on nearby objects
- Black holes absorb particles and grow
- Planet collisions merge into larger worlds
- Comet impacts trigger explosions
- Galaxies rotate dynamically

### Visual Effects
- Glowing star particle emission
- Flowing nebula color animation
- Black hole particle distortion & lensing
- Comet ion trails
- Collision explosions
- Adaptive cosmic color palette based on hand speed

### Extra
- Futuristic HUD with FPS, energy meter, gesture labels, statistics
- Background music adapts to gesture energy
- Screenshot universes (`S` key)
- Record & replay gesture sessions (`R` / `P`)
- Works without webcam in demo mode (mouse spawns stars)

## Tech Stack

- **Python 3.10+**
- **OpenCV** — webcam capture
- **MediaPipe** — real-time dual-hand tracking
- **Pygame** — rendering, particles, audio
- **NumPy** — shape detection math
- **SpeechRecognition** — voice commands (optional)

## Installation

```bash
# Clone or navigate to project
cd cosmic_gesture_forge

# Create virtual environment (recommended)
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

> **Note:** `pyaudio` may require extra setup on Windows. If voice commands fail, the app still runs — voice is optional. Install [PyAudio wheels](https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio) if needed.

## Run

```bash
python main.py
```

## Controls

| Key | Action |
|-----|--------|
| `ESC` / `Q` | Quit |
| `S` | Save screenshot |
| `R` | Toggle session recording |
| `P` | Replay recorded session |
| `H` | Toggle gesture help overlay |
| `F` | Toggle fullscreen |
| `SPACE` | Resume time (unfreeze) |
| `C` | Clear universe |

## Project Structure

```
cosmic_gesture_forge/
├── main.py              # Entry point
├── config.py            # Settings & cosmic palette
├── requirements.txt
├── core/
│   ├── gestures.py      # MediaPipe hand tracking
│   ├── shapes.py        # Air-drawn shape detection
│   ├── entities.py      # Stars, planets, galaxies...
│   ├── particles.py     # Particle system
│   ├── physics.py       # Gravity, collisions
│   ├── sequences.py     # AI gesture combo recognition
│   ├── voice.py         # Voice commands
│   ├── audio.py         # Adaptive music
│   ├── session.py       # Record/replay
│   └── universe.py      # Main orchestrator
├── ui/
│   └── hud.py           # Futuristic HUD
├── assets/              # Generated ambient audio
└── output/
    ├── screenshots/
    └── sessions/
```

## Portfolio Highlights

This project demonstrates:
- **Computer Vision** — real-time dual-hand landmark tracking
- **Real-time Interaction** — sub-16ms gesture-to-spawn pipeline
- **Physics Simulation** — gravity, absorption, collision merging
- **Procedural Generation** — galaxies, nebulas, alien symbols, ambient audio
- **AI Concepts** — gesture sequence recognition, combo unlocking
- **Graphics** — particle systems, glow effects, layered rendering

## License

MIT — forge your own universes freely.
