# 🏍️ Bike Racing Game (Ursina Engine)

A simple but fun 3D bike racing game built using Python and Ursina.
The goal is straightforward — ride as far as possible while avoiding hurdles.

---

## 🎮 Gameplay

* Control a bike on an endless road
* Avoid randomly placed hurdles
* Score increases based on distance covered
* Try to beat your **high score**

---

## 🕹️ Controls

| Key   | Action                |
| ----- | --------------------- |
| W / ↑ | Accelerate            |
| S / ↓ | Brake                 |
| A / ← | Move Left             |
| D / → | Move Right            |
| B     | Change Bike Skin      |
| N     | Change Road Texture   |
| V     | Change Camera View    |
| R     | Restart (after crash) |
| F11   | Toggle Fullscreen     |
| ESC   | Exit Game             |

---

## 🚀 How to Run

### 1. Install Python

Make sure Python 3.8+ is installed.

### 2. Install Dependencies

Open terminal in project folder:

```
pip install ursina
```

---

### 3. Run the Game

```
python bike1.py
```

---

## 📁 Project Structure

```
bike-racing-game/
│
├── bike1.py              # Main game file
├── race_world.py         # Road + hurdles logic
├── race_audio.py         # Sound system
├── race_config.py        # Game settings
├── bike1_high_score.txt  # Stores best score
│
└── assets/
    ├── bikes/
    ├── roads/
    ├── hurdles/
    ├── trees/
    └── sounds/
```

---

## ⚙️ Requirements

* Python 3.8+
* Ursina Engine
* Basic GPU support (for 3D rendering)

---

## ✨ Features

* Smooth bike movement and steering
* Multiple bike skins
* Different road textures
* Dynamic camera modes
* Sound effects (engine + crash)
* High score saving system

---
