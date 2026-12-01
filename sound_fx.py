import os
import pygame


class SoundManager:
    """Loads and plays the game sound effects safely."""

    def __init__(self):
        self.sounds = {}
        self.enabled = False
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            self.enabled = True
        except pygame.error:
            self.enabled = False

        # Load sound files if they exist inside the sounds/ folder
        self.load_sound("shoot", "sounds/shoot.wav")
        self.load_sound("explosion", "sounds/explosion.wav")
        self.load_sound("damage", "sounds/damage.wav")

    def load_sound(self, name, path):
        if self.enabled and os.path.exists(path):
            self.sounds[name] = pygame.mixer.Sound(path)

    def play(self, name):
        if self.enabled and name in self.sounds:
            self.sounds[name].play()