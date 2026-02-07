import array
import math

import pygame

from games.my_hunter.constants import DAMAGE_VOLUME, SQUEAK_VOLUME


class SoundGenerator:
    @staticmethod
    def sine_wave(freq, duration, sample_rate=22050):
        samples = int(sample_rate * duration)
        return [int(32767 * 0.5 * math.sin(2 * math.pi * freq * i / sample_rate)) for i in range(samples)]

    @staticmethod
    def create_squeak():
        samples = SoundGenerator.sine_wave(800, 0.1)
        SoundGenerator.apply_fadeout(samples, 0.7)
        return SoundGenerator.make_sound(samples, SQUEAK_VOLUME)

    @staticmethod
    def create_damage():
        sample_rate = 22050
        samples = []
        for i in range(int(sample_rate * 0.15)):
            t = i / sample_rate
            freq = 600 - 400 * (t / 0.15)
            samples.append(int(32767 * 0.5 * math.sin(2 * math.pi * freq * t)))
        SoundGenerator.apply_fadeout(samples, 0.6)
        return SoundGenerator.make_sound(samples, DAMAGE_VOLUME)

    @staticmethod
    def apply_fadeout(samples, fade_ratio):
        fade_start = int(fade_ratio * len(samples))
        for i in range(fade_start, len(samples)):
            fade = 1 - (i - fade_start) / (len(samples) - fade_start)
            samples[i] = int(samples[i] * fade)

    @staticmethod
    def make_sound(samples, volume):
        sound = pygame.sndarray.make_sound(array.array('h', samples))
        sound.set_volume(volume)
        return sound


def load_sound(path, volume, fallback=None):
    try:
        sound = pygame.mixer.Sound(path)
        sound.set_volume(volume)
        return sound
    except Exception:
        return fallback() if fallback else None


__all__ = ["SoundGenerator", "load_sound"]
