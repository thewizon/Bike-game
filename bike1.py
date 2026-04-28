from ursina import *

from race_audio import SoundManager
from race_config import (
    ACCELERATION,
    BIKE_TEXTURES,
    BRAKE_FORCE,
    CAMERA_MODES,
    COMPACT_WINDOW_SIZE,
    HIGH_SCORE_FILE,
    MAX_SPEED,
    ROAD_CENTER_Y,
    ROAD_LEFT,
    ROAD_RIGHT,
    ROAD_SEGMENT_LENGTH,
    ROAD_SEGMENTS,
    ROAD_TEXTURES,
    ROLLING_DRAG,
    SKY_COLOR,
    STEERING,
    WIDE_WINDOW_SIZE,
    WINDOW_SIZE,
)
from race_world import HurdleField, RoadChunk


def load_high_score():
    try:
        return int(HIGH_SCORE_FILE.read_text().strip())
    except (OSError, ValueError):
        return 0


def save_high_score(value):
    try:
        HIGH_SCORE_FILE.write_text(str(value))
    except OSError:
        pass


class BikeRace:
    def __init__(self):
        self.high_score = load_high_score()
        self.speed = 0.0
        self.distance = 0.0
        self.game_over = False
        self.steer_smooth = 0.0
        self.skin_index = 0
        self.camera_index = 0
        self.road_index = 0
        self.pending_road_texture = None
        self.road_update_index = 0
        self.next_bike_change_time = 0.0

        self.road_chunks = [
            RoadChunk(i * ROAD_SEGMENT_LENGTH, ROAD_TEXTURES[self.road_index])
            for i in range(ROAD_SEGMENTS)
        ]
        self.obstacles = HurdleField()
        self.sound = SoundManager()

        self.bike = Entity(
            model='assets/bikes/bike1.fbx',
            texture=BIKE_TEXTURES[self.skin_index],
            scale=(0.025, 0.03, 0.03),
            position=(0, ROAD_CENTER_Y, 18),
            rotation=(0, 0, 0),
            collider='box',
        )

        self.status_panel = Entity(parent=camera.ui, model='quad', color=color.rgba(5, 11, 18, 205), scale=(0.42, 0.19), position=(-0.50, -0.38))
        self.option_panel = Entity(parent=camera.ui, model='quad', color=color.rgba(5, 11, 18, 185), scale=(0.45, 0.16), position=(0.48, -0.39))
        self.speed_bar_back = Entity(parent=camera.ui, model='quad', color=color.rgba(28, 40, 48, 230), scale=(0.30, 0.018), position=(-0.50, -0.435))
        self.speed_bar = Entity(parent=camera.ui, model='quad', color=color.rgb(255, 196, 48), scale=(0.01, 0.013), position=(-0.645, -0.435))
        self.speed_text = Text(text='0 km/h', parent=camera.ui, origin=(0, 0), position=(-0.50, -0.325), scale=1.12, color=color.white)
        self.score_text = Text(text='0 m', parent=camera.ui, origin=(0, 0), position=(-0.50, -0.380), scale=0.86, color=color.azure)
        self.best_text = Text(text=f'BEST {self.high_score}', parent=camera.ui, origin=(0, 0), position=(-0.50, -0.475), scale=0.62, color=color.light_gray)
        self.skin_text = Text(text='BIKE 1/7', parent=camera.ui, origin=(0, 0), position=(0.48, -0.335), scale=0.68, color=color.azure)
        self.road_text = Text(text='ROAD 1/3', parent=camera.ui, origin=(0, 0), position=(0.48, -0.382), scale=0.68, color=color.rgb(255, 220, 85))
        self.camera_text = Text(text='CAM Close', parent=camera.ui, origin=(0, 0), position=(0.48, -0.429), scale=0.68, color=color.light_gray)
        self.controls_text = Text(text='B BIKE   N ROAD   V VIEW', parent=camera.ui, origin=(0, 0), position=(0.48, -0.478), scale=0.54, color=color.rgba(230, 238, 245, 210))
        self.game_over_text = Text(text='', origin=(0, 0), position=(0, 0.1), scale=2.6, color=color.white)
        self.restart_text = Text(text='', origin=(0, 0), position=(0, -0.02), scale=1.1, color=color.azure)

        DirectionalLight(rotation=(45, -35, 35), shadows=True)
        AmbientLight(color=color.rgba(120, 120, 120, 255))

        self.reset_camera()

    def reset_camera(self):
        camera_mode = CAMERA_MODES[self.camera_index]
        camera.fov = camera_mode['fov']
        camera.position = (0, camera_mode['height'], self.bike.z - camera_mode['distance'])
        camera.rotation = (camera_mode['pitch'], 0, 0)

    def change_bike_color(self):
        if time.time() < self.next_bike_change_time:
            return
        self.next_bike_change_time = time.time() + 0.25
        old_camera_position = Vec3(camera.position)
        old_camera_rotation = Vec3(camera.rotation)
        old_fov = camera.fov

        self.skin_index = (self.skin_index + 1) % len(BIKE_TEXTURES)
        self.bike.texture = BIKE_TEXTURES[self.skin_index]
        self.skin_text.text = f'BIKE {self.skin_index + 1}/{len(BIKE_TEXTURES)}'
        self.option_panel.color = color.rgba(20, 48, 70, 230)
        camera.position = old_camera_position
        camera.rotation = old_camera_rotation
        camera.fov = old_fov

    def change_road(self):
        self.road_index = (self.road_index + 1) % len(ROAD_TEXTURES)
        self.pending_road_texture = ROAD_TEXTURES[self.road_index]
        self.road_update_index = 0
        self.road_text.text = f'ROAD {self.road_index + 1}/{len(ROAD_TEXTURES)}'
        self.option_panel.color = color.rgba(60, 45, 15, 230)

    def change_camera(self):
        self.camera_index = (self.camera_index + 1) % len(CAMERA_MODES)
        self.camera_text.text = f"CAM {CAMERA_MODES[self.camera_index]['name']}"
        self.option_panel.color = color.rgba(35, 34, 60, 230)

    def reset(self):
        self.speed = 0.0
        self.distance = 0.0
        self.game_over = False
        self.steer_smooth = 0.0

        self.bike.position = (0, ROAD_CENTER_Y, 18)
        self.bike.rotation = (0, 0, 0)
        self.game_over_text.text = ''
        self.restart_text.text = ''
        self.reset_camera()

        for i, chunk in enumerate(self.road_chunks):
            chunk.reset(i * ROAD_SEGMENT_LENGTH, ROAD_TEXTURES[self.road_index])

        self.obstacles.reset()

    def finish_race(self):
        self.game_over = True
        self.sound.play_crash()
        self.speed = 0.0
        final_score = int(self.distance)

        if final_score > self.high_score:
            self.high_score = final_score
            save_high_score(self.high_score)

        self.game_over_text.text = 'GAME OVER'
        self.restart_text.text = f'Score: {final_score} m   Best: {self.high_score} m   Press R to restart'
        self.best_text.text = f'Best: {self.high_score} m'

    def recycle_world(self):
        for chunk in self.road_chunks:
            chunk.recycle_if_needed(self.bike.z, ROAD_TEXTURES[self.road_index])

        self.obstacles.recycle(self.bike.z)

    def update_road_transition(self):
        if not self.pending_road_texture:
            return

        chunks_per_frame = 2
        for _ in range(chunks_per_frame):
            if self.road_update_index >= len(self.road_chunks):
                self.pending_road_texture = None
                return
            self.road_chunks[self.road_update_index].set_road_texture(self.pending_road_texture)
            self.road_update_index += 1

    def update_bike(self):
        throttle = held_keys['up arrow'] or held_keys['w']
        braking = held_keys['down arrow'] or held_keys['s']
        steer_input = held_keys['right arrow'] + held_keys['d'] - held_keys['left arrow'] - held_keys['a']
        self.steer_smooth = lerp(self.steer_smooth, steer_input, 8 * time.dt)

        if throttle:
            pull = ACCELERATION * (1 - (self.speed / MAX_SPEED) * 0.42)
            self.speed += pull * time.dt
        else:
            self.speed -= ROLLING_DRAG * time.dt

        if braking:
            self.speed -= BRAKE_FORCE * time.dt

        self.speed = clamp(self.speed, 0, MAX_SPEED)
        speed_ratio = clamp(self.speed / MAX_SPEED, 0, 1)

        steer_strength = STEERING * (0.35 + speed_ratio * 0.8)
        self.bike.x += self.steer_smooth * steer_strength * time.dt
        self.bike.x = clamp(self.bike.x, ROAD_LEFT, ROAD_RIGHT)
        self.bike.z += self.speed * time.dt

        lean = -self.steer_smooth * speed_ratio * 13
        self.bike.rotation_z = lerp(self.bike.rotation_z, lean, 6 * time.dt)
        self.bike.rotation_y = lerp(self.bike.rotation_y, self.steer_smooth * 5, 5 * time.dt)

        self.distance = max(self.distance, self.bike.z - 18)

    def update_camera(self):
        speed_ratio = clamp(self.speed / MAX_SPEED, 0, 1)
        camera_mode = CAMERA_MODES[self.camera_index]
        chase_distance = camera_mode['distance'] + speed_ratio * camera_mode['speed_distance']
        camera_height = camera_mode['height'] + speed_ratio * camera_mode['speed_height']
        side_follow = self.bike.x * (camera_mode['side'] + speed_ratio * 0.08)

        target_pos = Vec3(side_follow, camera_height, self.bike.z - chase_distance)
        camera.position = lerp(camera.position, target_pos, 7.0 * time.dt)
        camera.rotation_x = lerp(camera.rotation_x, camera_mode['pitch'] + speed_ratio * camera_mode['speed_pitch'], 4.2 * time.dt)
        camera.rotation_z = lerp(camera.rotation_z, -self.bike.rotation_z * 0.07, 5.5 * time.dt)
        camera.fov = lerp(camera.fov, camera_mode['fov'] + speed_ratio * camera_mode['speed_fov'], 3.0 * time.dt)

    def check_hurdles(self):
        if self.obstacles.hit_bike(self.bike):
            self.finish_race()

    def update_ui(self):
        self.speed_text.text = f'{int(self.speed * 3.6)} km/h'
        self.score_text.text = f'{int(self.distance)} m'
        self.best_text.text = f'BEST {self.high_score}'
        speed_ratio = clamp(self.speed / MAX_SPEED, 0, 1)
        bar_width = 0.29 * speed_ratio
        self.speed_bar.scale_x = max(0.01, bar_width)
        self.speed_bar.x = -0.645 + bar_width / 2
        self.option_panel.color = lerp(self.option_panel.color, color.rgba(5, 11, 18, 185), 4 * time.dt)

    def update(self):
        self.sound.update_engine(self.speed, MAX_SPEED, self.game_over)

        if self.game_over:
            self.update_camera()
            return

        self.update_bike()
        self.update_road_transition()
        self.recycle_world()
        self.check_hurdles()
        self.update_camera()
        self.update_ui()


app = Ursina()
window.size = WINDOW_SIZE
window.fullscreen = True
window.color = color.rgb(*SKY_COLOR)

race = BikeRace()


def input(key):
    if key == 'b' and not race.game_over:
        race.change_bike_color()
    if key == 'n' and not race.game_over:
        race.change_road()
    if key == 'v':
        race.change_camera()
    if key == 'r' and race.game_over:
        race.reset()
    if key == 'f11':
        window.fullscreen = not window.fullscreen
    if key == 'f10':
        window.fullscreen = False
        window.size = WINDOW_SIZE
    if key == 'f9':
        window.fullscreen = False
        window.size = COMPACT_WINDOW_SIZE
    if key == 'f8':
        window.fullscreen = False
        window.size = WIDE_WINDOW_SIZE
    if key == 'escape':
        application.quit()


def update():
    race.update()


app.run()
