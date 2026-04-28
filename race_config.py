from pathlib import Path


WINDOW_SIZE = (1100, 750)
COMPACT_WINDOW_SIZE = (900, 560)
WIDE_WINDOW_SIZE = (1280, 780)
SKY_COLOR = (118, 168, 218)

ROAD_LEFT = -7.2
ROAD_RIGHT = 7.2
ROAD_CENTER_Y = -8.9
ROAD_SEGMENT_LENGTH = 100
ROAD_SEGMENTS = 6
HURDLE_COUNT = 8

HIGH_SCORE_FILE = Path('bike1_high_score.txt')

ACCELERATION = 14.0
BRAKE_FORCE = 34.0
ROLLING_DRAG = 3.2
MAX_SPEED = 83.0
STEERING = 8.2

BIKE_TEXTURES = [
    'assets/bikes/textures/1.png',
    'assets/bikes/textures/2.png',
    'assets/bikes/textures/3.png',
    'assets/bikes/textures/4.png',
    'assets/bikes/textures/5.png',
    'assets/bikes/textures/6.png',
    'assets/bikes/textures/7.png',
]

ROAD_TEXTURES = [
    'assets/roads/textures/1.png',
    'assets/roads/textures/2.png',
    'assets/roads/textures/3.png',
]

TREE_TEXTURES = [
    'assets/trees/1.png',
    'assets/trees/2.png',
    'assets/trees/3.png',
]

HURDLE_TEXTURES = [
    'assets/hurdles/textures/1.png',
]

CAMERA_MODES = [
    {
        'name': 'Close',
        'distance': 10.5,
        'speed_distance': 3.0,
        'height': -4.35,
        'speed_height': 0.8,
        'fov': 61,
        'speed_fov': 6,
        'pitch': 14,
        'speed_pitch': 4,
        'side': 0.7,
    },
    {
        'name': 'Chase',
        'distance': 16.0,
        'speed_distance': 5.0,
        'height': -3.55,
        'speed_height': 1.0,
        'fov': 68,
        'speed_fov': 7,
        'pitch': 12,
        'speed_pitch': 4,
        'side': 0.58,
    },
    {
        'name': 'Road',
        'distance': 7.5,
        'speed_distance': 2.0,
        'height': -5.15,
        'speed_height': 0.35,
        'fov': 58,
        'speed_fov': 4,
        'pitch': 18,
        'speed_pitch': 2,
        'side': 0.82,
    },
]

SOUND_FILES = {
    'engine': Path('assets/sounds/engine.wav'),
    'crash': Path('assets/sounds/crash.wav'),
}
