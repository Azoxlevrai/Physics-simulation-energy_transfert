# Pixel Object Simulation

A particle physics sandbox built with pygame. Pixels are spawned continuously and interact based on simplified physics laws: kinetic energy, mass/energy transfer on collision, fusion, and fission.

![Python](https://img.shields.io/badge/python-3.13-blue) ![pygame](https://img.shields.io/badge/pygame-2.x-green)

## Overview

Each pixel is a particle with a **mass** and a **speed**, from which its **kinetic energy** is derived:

```
E = 1/2 * m * v^2
```

Pixels move, bounce off the window walls, and collide with each other. On every collision, mass and energy are exchanged while total system energy is conserved. This produces emergent behavior: heavy, slow particles grow at the expense of small fast ones, and unstable large particles split back apart.

## Physics model

- **Kinetic energy** — each pixel stores `E = 0.5 * m * v²`. When mass changes, speed adapts automatically (`v = sqrt(2E / m)`).
- **Collision transfer** — the bigger pixel gives mass to the smaller one; the transfer rate decreases the faster the collision (shorter contact time). Energy moves proportionally to mass, so the global total stays constant.
- **Fusion** — two pixels of similar mass that stay in contact long enough merge into one, combining their mass and energy.
- **Breakout (fission)** — a pixel is *stable* when its mass-to-speed ratio is close to π. The further from π, the higher its chance to split into two smaller pixels, dividing its energy equally between them.
- **Color** — pixel brightness maps to its energy: dark = cold and slow, bright = hot and fast.

## Features

- Continuous random spawning of particles (capped at a configurable maximum)
- Real-time collision, fusion, and fission simulation with energy conservation
- Camera controls: pan by dragging, zoom with the mouse wheel (zooms toward the cursor)
- **Data overlay**: click the DATA button (top-right) to pause and view live statistics:
  - total pixel count, total system energy, total system mass, frames elapsed
  - histograms of mass, speed, and stability distributions
  - a mass-vs-speed scatter plot colored by stability (green = stable, red = unstable)

## Controls

| Input | Action |
|---|---|
| Left-click + drag | Pan the camera |
| Mouse wheel | Zoom in / out (toward the cursor) |
| DATA / RESUME button (top-right) | Pause the simulation and toggle the statistics overlay |
| Close window | Quit |

Note: dragging and zooming are disabled while paused.

## Requirements

- Python 3.13
- [pygame](https://www.pygame.org/)

## Installation

```bash
git clone <repository-url>
cd "physics test"
pip install pygame
```

## Usage

```bash
python physics.py
```

The simulation window opens at 1920x1080 and runs at 60 FPS. Particles spawn and interact automatically — just watch, pan, and zoom.

## Configuration

All tunable values live in `settings.py`:

| Setting | Default | Description |
|---|---|---|
| `WIDTH`, `HEIGHT` | 1920, 1080 | Window size |
| `FPS` | 60 | Target frame rate |
| `PIXELS_PER_FRAME` | 20 | New particles spawned each frame |
| `MAX_PIXELS` | 250 | Maximum number of particles at any time |
| `PIXEL_SIZE` | 1 | Base size scale (1 mass unit = 1 pixel of size) |
| `PI` | math.pi | Stability constant used by the breakout rule |
| `DATA_BUTTON_RECT` | top-right | Position and size of the DATA/RESUME button |

## Project structure

```
physics.py     # Entry point: pygame setup and the main game loop
pixel.py       # Pixel class: energy, movement, collisions, fusion, breakout
utility.py     # Event handling (pan/zoom/pause), spawning, update pipeline
statistics.py  # DATA button and the paused statistics overlay (histograms, scatter plot)
settings.py    # All tunable simulation and UI constants
```

## Contact

For any questions, bugs, or issues related to the app, contact me at azoxlevrai@gmail.com
