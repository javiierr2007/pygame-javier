import json
import os
import random
import pygame

PROGRESS_FILE = "progress.json"
LEVEL_DURATION_SECONDS = 90  # 1 minute and 30 seconds per level

LEVELS = {
    1: {
        "name": "Level 1: Outer Belt",
        "bg_color": (10, 15, 35),
        "star_color": (210, 225, 255),
        "accent_color": (80, 180, 255),
        "spawn_ms": 1100,
        "min_spawn_ms": 320,
        "meteor_speed_min": 2,
        "meteor_speed_max": 5,
        "enemy_spawn_ms": 4200,
        "enemy_speed_x": 2,
        "enemy_fire_ms": 2200,
        "scroll_speed": 2,
    },
    2: {
        "name": "Level 2: Crimson Nebula",
        "bg_color": (35, 10, 25),
        "star_color": (255, 215, 225),
        "accent_color": (255, 95, 130),
        "spawn_ms": 920,
        "min_spawn_ms": 250,
        "meteor_speed_min": 3,
        "meteor_speed_max": 6,
        "enemy_spawn_ms": 3300,
        "enemy_speed_x": 3,
        "enemy_fire_ms": 1850,
        "scroll_speed": 3,
    },
    3: {
        "name": "Level 3: Emerald Sector",
        "bg_color": (10, 35, 30),
        "star_color": (205, 255, 235),
        "accent_color": (70, 235, 175),
        "spawn_ms": 780,
        "min_spawn_ms": 200,
        "meteor_speed_min": 4,
        "meteor_speed_max": 7,
        "enemy_spawn_ms": 2600,
        "enemy_speed_x": 3,
        "enemy_fire_ms": 1500,
        "scroll_speed": 4,
    },
    4: {
        "name": "Level 4: Solar Core",
        "bg_color": (40, 22, 8),
        "star_color": (255, 240, 195),
        "accent_color": (255, 175, 55),
        "spawn_ms": 650,
        "min_spawn_ms": 160,
        "meteor_speed_min": 5,
        "meteor_speed_max": 8,
        "enemy_spawn_ms": 2100,
        "enemy_speed_x": 4,
        "enemy_fire_ms": 1200,
        "scroll_speed": 5,
    },
}


def load_unlocked_level():
    """Load the highest unlocked level from progress.json (default is 1)."""
    if os.path.exists(PROGRESS_FILE):
        try:
            with open(PROGRESS_FILE, "r") as file:
                data = json.load(file)
                level = int(data.get("unlocked_level", 1))
                if 1 <= level <= len(LEVELS):
                    return level
        except Exception:
            pass
    return 1


def save_unlocked_level(level):
    """Save the highest unlocked level to progress.json."""
    with open(PROGRESS_FILE, "w") as file:
        json.dump({"unlocked_level": level}, file)


class ScrollingBackground:
    """Space background with moving stars."""

    def __init__(self, width, height, level_config):
        self.width = width
        self.height = height
        self.config = level_config
        self.stars = []

        # Create 80 stars with random positions and sizes
        for _ in range(80):
            x = random.randint(0, width - 1)
            y = random.randint(0, height - 1)
            size = random.randint(2, 4)
            self.stars.append([x, y, size])

    def update(self):
        # Move every star downward and reset to top when it leaves the screen
        speed = self.config["scroll_speed"]
        for star in self.stars:
            star[1] += speed
            if star[1] > self.height:
                star[1] = 0
                star[0] = random.randint(0, self.width - 1)

    def draw(self, screen):
        screen.fill(self.config["bg_color"])
        star_color = self.config["star_color"]
        for star in self.stars:
            pygame.draw.rect(screen, star_color, (star[0], star[1], star[2], star[2]))