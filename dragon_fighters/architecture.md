# Dragon Fighters - Game Architecture Definitions

This document details the software architecture, design patterns, animation pipelines, and mechanics of **Dragon Fighters**, a Pygame-based 2D fighting game.

---

## 1. Directory Structure
When restructured, the game components are organized as follows:
```
Dragon Fighters/
├── architecture.md                        # This architecture definition document
├── dragon_fighters.py                     # Main game executable and logic engine
├── generate_assets.py                     # Master asset generator orchestrator
├── generate_goku_sample_style_assets.py   # Goku sprite sheet crop/key/scale pipeline
├── generate_vegeta_sample_style_assets.py # Vegeta sprite sheet crop/key/scale pipeline
├── generate_pixel_assets.py               # Legacy programmatic character drawer
├── gokusample.png                         # Color map trace reference for Goku base
└── assets/                                # Directory containing output PNG sprites
    ├── goku_base_idle_0.png
    ├── vegeta_ssj_charge_1.png
    └── ...
```

---

## 2. Core Modules & Execution Flow

```mermaid
graph TD
    A[main in dragon_fighters.py] --> B[Initialize Pygame & Window]
    B --> C[Load Sprites into Memory]
    C --> D[Initialize Fighter Players]
    D --> E[Game Loop]
    E --> F[Handle Inputs KBD/AI]
    F --> G[Update Player Physics & State]
    G --> H[Check Collisions & Hitboxes]
    H --> I[Draw & Blit Surfaces]
    I --> E
```

### 2.1 Main Loop (`dragon_fighters.py`)
The game loop runs at 60 FPS and coordinates input handling, physics updates, combat detection, and rendering:
- **Input Handling**: Translates keyboard inputs for Player 1 and runs a simple randomized/heuristic decision tree for the AI (Player 2).
- **Physics Engine**: Applies gravity, manages vertical velocities, handles flight toggles, and clamps positions inside horizontal screen boundaries.
- **State Machine**: Transitions fighters between mutually exclusive states (`idle`, `attack`, `damage`, `defense`, `charge`, `fusion`).

---

## 3. State & Animation System

Animations are managed dynamically based on the current state of the character. Each state maps to a specific list of sprites loaded from the `assets/` directory.

### 3.1 Animation States Configuration
The engine supports the following default animation frame counts:
- `idle`: 2 frames (loops)
- `charge`: 2 frames (loops)
- `fusion`: 2 frames (duration-bounded loop)
- `attack`: 1 frame (duration-bounded single frame)
- `damage`: 1 frame (duration-bounded single frame)
- `defense`: 1 frame (state-clamped single frame)

### 3.2 Sprite Slicing & Processing Pipeline
To load and align pixel sprites correctly, the generator scripts:
1. **Key out Background**: Remove purple cell backgrounds `(63, 61, 103)` and cyan borders `(74, 209, 254)` / `(16, 195, 254)`.
2. **Crop to Bounding Box**: Trim crops to the exact bounding box of non-transparent pixels, ensuring no outer border lines remain.
3. **Nearest-Neighbor Scaling**: Scale crops up or down to target pixel heights (typically `72` for standard actions, or `76` for charging states containing auras) using nearest-neighbor filtering to preserve sharp pixel art edges.
4. **Baseline Floor Grounding**: Center the scaled sprites horizontally inside the target `80x80` canvas, and translate the lowest non-transparent pixel vertically to `y = 79` so that characters rest flush on the floor.

---

## 4. Combat & Abilities Mechanics

### 4.1 Basic Hits
- **Punch**: Short-range collision hitbox, deals low base damage, and triggers state `'attack'` for 15 frames.
- **Kick**: Longer range hitbox, deals medium damage, and triggers state `'attack'` for 20 frames.

### 4.2 Special Cinematic Moves
- **Goku SSJ4 (20x Kamehameha - 'x')**: Initiates a screen-shake, charges two red spheres, and shoots a giant crimson beam across the horizontal screen axis.
- **Vegeta Base/SSJ (Final Flash - 'q')**: Concentrates yellow sparks at hands and fires a yellow laser beam.
- **Super 17 (Electro Eclipse Bomb - 'q')**: Fires a small, highly concentrated black/red energy ball surrounded by orbiting particles.
- **Super 17 (Absorption Barrier - 'e')**: Generates a barrier that absorbs 1/3 of incoming attack energy and restores health/Ki.
- **Fusion Transformation**: Combines Goku and Vegeta into Vegito/Gogeta, resetting health and multiplying stats by 1.25. Combo limits prevent one-shots.
