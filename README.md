# Find Rocky

A 3D scanning game where you aim and scan to locate the hidden target "Rocky" in space.

## Description

You're a stationary ship at the origin of a starfield. Use arrow keys to aim your scanner, then press SPACE to scan. Rocky is hidden somewhere in the 3D space around you. Find him by interpreting the scan returns and crosshair hints!

## Requirements

- Python 3.8+
- Ursina game engine

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/tracyhn/find_rocky.git
   cd find_rocky
   ```

2. Create a virtual environment:
   ```bash
   python -m venv .venv
   ```

3. Activate the environment:
   - Windows: `.venv\Scripts\activate`
   - macOS/Linux: `source .venv/bin/activate`

4. Install dependencies:
   ```bash
   pip install ursina
   ```

## Running the Game

With the virtual environment activated:
```bash
python game.py
```

## Controls

- **Arrow Keys**: Aim scanner (left/right/up/down)
- **SPACE**: Perform scan
- **C**: Toggle cheat sheet (scan hints on/off)
- **R**: Restart game (when end screen is shown)

## Gameplay

- Crosshair color gives hints:
  - Gray: Wrong direction
  - White: Far away
  - Yellow: Getting closer
  - Lime: Very close

- Scan returns:
  - "NO RETURN": Too far off
  - "NEAR/WEAK/STRONG RETURN": Close but not direct hit
  - "DIRECT HIT": You found Rocky!

- After a direct hit, Rocky flashes briefly, then the end screen appears.

## Features

- Stationary player with rotating aim
- Radar showing your aim direction
- Starfield environment
- Cheat sheet toggle for hints
- Restart functionality