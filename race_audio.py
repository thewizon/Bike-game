from ursina import Audio

from race_config import SOUND_FILES


class SoundManager:
    def __init__(self):
        self.engine = self.load_sound('engine', loop=True, autoplay=False)
        self.crash = self.load_sound('crash', loop=False, autoplay=False)

    def load_sound(self, name, loop, autoplay):
        path = SOUND_FILES[name]
        if not path.exists():
            return None
        return Audio(str(path), loop=loop, autoplay=autoplay)

    def update_engine(self, speed, max_speed, game_over):
        if not self.engine:
            return

        if game_over or speed <= 1:
            if self.engine.playing:
                self.engine.stop()
            return

        if not self.engine.playing:
            self.engine.play()

        speed_ratio = min(speed / max_speed, 1)
        self.engine.volume = 0.18 + speed_ratio * 0.35

    def play_crash(self):
        if self.crash:
            self.crash.play()
