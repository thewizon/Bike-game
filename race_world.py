from ursina import *
import random

from race_config import (
    HURDLE_COUNT,
    HURDLE_TEXTURES,
    ROAD_CENTER_Y,
    ROAD_LEFT,
    ROAD_RIGHT,
    ROAD_SEGMENT_LENGTH,
    ROAD_SEGMENTS,
    ROAD_TEXTURES,
    TREE_TEXTURES,
)
from pathlib import Path


HURDLE_MARKER_COLORS = [
    color.rgb(255, 225, 35),
    color.rgb(35, 215, 255),
    color.rgb(255, 90, 45),
    color.rgb(180, 255, 70),
]


def find_hurdle_models():
    models = []
    for pattern in ('*.fbx', '*.glb', '*.obj'):
        models.extend(Path('assets/hurdles').glob(pattern))
    return [str(path) for path in models] or ['assets/hurdles/hurdle.fbx']


class RoadChunk:
    def __init__(self, z, road_texture=None):
        self.road_texture = road_texture or ROAD_TEXTURES[0]
        self.root = Entity(position=(0, 0, z))
        self.road = Entity(
            parent=self.root,
            model='assets/roads/road.glb',
            texture=self.road_texture,
            scale=(1, 10, 50),
            position=(0, -9, 0),
            texture_scale=(10, 10),
        )
        self.grass_left = Entity(
            parent=self.root,
            model='cube',
            color=color.rgb(42, 116, 53),
            scale=(16, 0.08, ROAD_SEGMENT_LENGTH),
            position=(-16.4, -9.18, 0),
        )
        self.grass_right = duplicate(self.grass_left, parent=self.root, x=16.4)
        self.shoulder_left = Entity(
            parent=self.root,
            model='cube',
            color=color.rgb(86, 88, 76),
            scale=(0.28, 0.06, ROAD_SEGMENT_LENGTH),
            position=(ROAD_LEFT - 0.45, -8.86, 0),
        )
        self.shoulder_right = duplicate(self.shoulder_left, parent=self.root, x=ROAD_RIGHT + 0.45)
        self.lane_marks = [
            Entity(
                parent=self.root,
                model='cube',
                color=color.rgb(230, 225, 190),
                scale=(0.16, 0.04, 7),
                position=(0, -8.74, mark_z),
            )
            for mark_z in range(-40, 50, 20)
        ]
        self.trees = []
        for side in (-1, 1):
            for _ in range(4):
                tree = RoadsideTree(self.root, side)
                self.trees.append(tree)

    def set_road_texture(self, road_texture):
        self.road_texture = road_texture
        self.road.texture = road_texture

    def reset(self, z, road_texture=None):
        self.root.z = z
        self.randomize(road_texture)

    def randomize(self, road_texture=None):
        if road_texture:
            self.set_road_texture(road_texture)
        else:
            self.road.texture = self.road_texture
        for tree in self.trees:
            tree.randomize()

    def recycle_if_needed(self, bike_z, road_texture=None):
        if self.root.z < bike_z - ROAD_SEGMENT_LENGTH * 2:
            self.root.z += ROAD_SEGMENT_LENGTH * ROAD_SEGMENTS
            self.randomize(road_texture)


class RoadsideTree:
    def __init__(self, parent, side):
        self.side = side
        self.root = Entity(
            parent=parent,
            model='assets/trees/tree.fbx',
            texture='assets/trees/3.png',
            scale=(0.011, 0.011, 0.011),
        )
        self.randomize()

    def randomize(self):
        self.root.x = self.side * random.uniform(18, 25)
        self.root.y = -8
        self.root.z = random.uniform(-ROAD_SEGMENT_LENGTH * 0.42, ROAD_SEGMENT_LENGTH * 0.42)
        self.root.rotation_y = random.uniform(0, 360)
        tree_scale = random.uniform(0.011, 0.015)
        self.root.scale = (tree_scale, tree_scale, tree_scale)
        self.root.texture = random.choice(TREE_TEXTURES)


class HurdleField:
    def __init__(self):
        self.next_z = 150
        self.items = []
        self.hurdle_models = find_hurdle_models()
        for _ in range(HURDLE_COUNT):
            marker_color = random.choice(HURDLE_MARKER_COLORS)
            root = Entity()
            hurdle = Entity(
                parent=root,
                model=random.choice(self.hurdle_models),
                texture=random.choice(HURDLE_TEXTURES),
                scale=(0.012, 0.012, 0.0035),
                position=(0, 0, 0),
                collider='box',
            )
            left_marker = Entity(
                parent=root,
                model='cube',
                color=marker_color,
                scale=(0.36, 3.4, 0.36),
                position=(-1.6, 1.85, 0),
            )
            right_marker = duplicate(left_marker, parent=root, x=1.6)
            beacon = Entity(
                parent=root,
                model='cube',
                color=color.rgb(235, 35, 30),
                scale=(4.1, 0.28, 0.36),
                position=(0, 3.1, 0),
            )
            face_plate = Entity(
                parent=root,
                model='cube',
                color=color.rgba(255, 245, 70, 210),
                scale=(3.6, 1.0, 0.12),
                position=(0, 1.2, -0.08),
            )
            warning = Entity(
                model='cube',
                color=marker_color,
                scale=(5.3, 0.08, 1.0),
                position=(0, -8.72, 0),
            )
            self.items.append((root, hurdle, left_marker, right_marker, beacon, face_plate, warning))
        self.reset()

    def reset(self):
        self.next_z = 150
        for root, hurdle, left_marker, right_marker, beacon, face_plate, warning in self.items:
            self.next_z += random.randint(90, 150)
            self.place(root, hurdle, left_marker, right_marker, warning, self.next_z)

    def place(self, root, hurdle, left_marker, right_marker, warning, z):
        x = random.uniform(ROAD_LEFT + 1.0, ROAD_RIGHT - 1.0)
        marker_color = random.choice(HURDLE_MARKER_COLORS)
        hurdle.model = random.choice(self.hurdle_models)
        hurdle.texture = random.choice(HURDLE_TEXTURES)
        left_marker.color = marker_color
        right_marker.color = marker_color
        warning.color = marker_color
        root.position = (x, ROAD_CENTER_Y, z)
        root.rotation_y = random.uniform(-5, 5)
        root.enabled = True
        warning.position = (x, -8.71, z - 10)
        warning.enabled = True

    def recycle(self, bike_z):
        for root, hurdle, left_marker, right_marker, beacon, face_plate, warning in self.items:
            if root.z < bike_z - 45:
                difficulty_factor = min(1 + (self.next_z / 2000), 2.5)
                gap = int(random.randint(95, 165) / difficulty_factor)
                self.next_z += max(60, gap)
                self.place(root, hurdle, left_marker, right_marker, warning, self.next_z)

    def hit_bike(self, bike):
        for root, hurdle, left_marker, right_marker, beacon, face_plate, warning in self.items:
            if root.enabled and abs(root.z - bike.z) < 3.2 and abs(root.x - bike.x) < 1.75:
                return True
        return False
