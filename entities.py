import random
import pygame


class Player(pygame.sprite.Sprite):
    """Spaceship controlled by the player."""

    def __init__(self, x, y, color, screen_width, screen_height):
        super().__init__()
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.color = color
        self.speed = 5

        self.image = self.create_ship_surface(color)
        self.rect = self.image.get_rect(center=(x, y))
        self.mask = pygame.mask.from_surface(self.image)

        self.shoot_cooldown_ms = 260
        self.last_shot_ms = 0

    def create_ship_surface(self, color):
        # Draw a spaceship with wings, body, cockpit, and engine flame
        surf = pygame.Surface((46, 46), pygame.SRCALPHA)
        pygame.draw.polygon(surf, color, [(23, 8), (43, 38), (29, 34), (23, 28)])
        pygame.draw.polygon(surf, color, [(23, 8), (3, 38), (17, 34), (23, 28)])
        pygame.draw.polygon(surf, (255, 255, 255), [(23, 2), (31, 34), (23, 29), (15, 34)])
        pygame.draw.circle(surf, (255, 230, 80), (23, 18), 4)
        pygame.draw.polygon(surf, (255, 70, 70), [(18, 33), (21, 43), (23, 36), (25, 43), (28, 33)])
        return surf

    def reset(self, x, y, speed=5):
        self.rect.center = (x, y)
        self.speed = speed
        self.last_shot_ms = 0

    def update(self, keys, up_key, down_key, left_key, right_key):
        if keys[left_key]:
            self.rect.x -= self.speed
        if keys[right_key]:
            self.rect.x += self.speed
        if keys[up_key]:
            self.rect.y -= self.speed
        if keys[down_key]:
            self.rect.y += self.speed

        # Keep spaceship inside screen boundaries
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > self.screen_width:
            self.rect.right = self.screen_width
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > self.screen_height:
            self.rect.bottom = self.screen_height

    def shoot(self, now_ms):
        if now_ms - self.last_shot_ms >= self.shoot_cooldown_ms:
            self.last_shot_ms = now_ms
            return PlayerBullet(self.rect.centerx, self.rect.top)
        return None


class PlayerBullet(pygame.sprite.Sprite):
    """Laser bullet fired upward by a player."""

    def __init__(self, x, y):
        super().__init__()
        self.image = pygame.Surface((6, 16))
        self.image.fill((255, 240, 90))
        self.rect = self.image.get_rect(midbottom=(x, y))
        self.mask = pygame.mask.from_surface(self.image)
        self.speed_y = -10

    def update(self):
        self.rect.y += self.speed_y
        if self.rect.bottom < 0:
            self.kill()


class Meteorite(pygame.sprite.Sprite):
    """Rotating meteorite that splits into smaller pieces when shot."""

    def __init__(self, screen_width, screen_height, tier=3, x=None, y=None, vx=None, vy=None, speed_min=3, speed_max=6):
        super().__init__()
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.tier = tier  # 3 = big, 2 = medium, 1 = small

        if tier == 3:
            size = 64
            self.points_value = 5
        elif tier == 2:
            size = 42
            self.points_value = 10
        else:
            size = 24
            self.points_value = 15

        self.size = size
        self.base_image = self.create_rock_surface(size)
        self.angle = random.randint(0, 359)
        self.rot_speed = random.choice([-4, -3, -2, 2, 3, 4])

        self.image = pygame.transform.rotate(self.base_image, self.angle)
        self.mask = pygame.mask.from_surface(self.image)

        if x is None:
            x = random.randint(size, screen_width - size)
        if y is None:
            y = -size

        self.rect = self.image.get_rect(center=(x, y))
        self.vx = vx if vx is not None else random.choice([-1, 0, 1])
        self.vy = vy if vy is not None else random.randint(speed_min, speed_max)

    def create_rock_surface(self, size):
        surf = pygame.Surface((size, size), pygame.SRCALPHA)
        points = [
            (size * 0.5, 0),
            (size, size * 0.3),
            (size * 0.85, size),
            (size * 0.15, size),
            (0, size * 0.35),
        ]
        pygame.draw.polygon(surf, (135, 95, 75), points)
        pygame.draw.polygon(surf, (200, 160, 135), points, 2)
        pygame.draw.circle(surf, (95, 65, 50), (int(size * 0.35), int(size * 0.45)), max(2, size // 8))
        pygame.draw.circle(surf, (95, 65, 50), (int(size * 0.65), int(size * 0.65)), max(2, size // 10))
        return surf

    def split(self, speed_min, speed_max):
        """Return two smaller meteorites if tier > 1."""
        if self.tier <= 1:
            return []
        next_tier = self.tier - 1
        left_piece = Meteorite(
            self.screen_width,
            self.screen_height,
            tier=next_tier,
            x=self.rect.centerx - 15,
            y=self.rect.centery,
            vx=-2,
            vy=self.vy + 1,
            speed_min=speed_min,
            speed_max=speed_max,
        )
        right_piece = Meteorite(
            self.screen_width,
            self.screen_height,
            tier=next_tier,
            x=self.rect.centerx + 15,
            y=self.rect.centery,
            vx=2,
            vy=self.vy + 1,
            speed_min=speed_min,
            speed_max=speed_max,
        )
        return [left_piece, right_piece]

    def update(self):
        # Rotate sprite and update collision mask
        self.angle = (self.angle + self.rot_speed) % 360
        center = self.rect.center
        self.image = pygame.transform.rotate(self.base_image, self.angle)
        self.rect = self.image.get_rect(center=center)
        self.mask = pygame.mask.from_surface(self.image)

        self.rect.x += self.vx
        self.rect.y += self.vy

        # Bounce on side walls
        if self.rect.left < 0:
            self.rect.left = 0
            self.vx = abs(self.vx)
        elif self.rect.right > self.screen_width:
            self.rect.right = self.screen_width
            self.vx = -abs(self.vx)

        if self.rect.top > self.screen_height + 20:
            self.kill()


class EnemyShip(pygame.sprite.Sprite):
    """Alien spaceship that patrols horizontally and shoots downward."""

    def __init__(self, screen_width, speed_x=2, fire_interval_ms=1800):
        super().__init__()
        self.screen_width = screen_width
        self.image = self.create_enemy_surface()
        self.rect = self.image.get_rect(center=(random.randint(60, screen_width - 60), -26))
        self.mask = pygame.mask.from_surface(self.image)

        self.target_y = random.randint(60, 160)
        self.vx = speed_x * random.choice([-1, 1])
        self.vy = 3
        self.fire_interval_ms = fire_interval_ms
        self.last_shot_ms = pygame.time.get_ticks()
        self.points_value = 20

    def create_enemy_surface(self):
        surf = pygame.Surface((48, 36), pygame.SRCALPHA)
        hull = [(24, 34), (4, 12), (14, 4), (34, 4), (44, 12)]
        pygame.draw.polygon(surf, (190, 45, 195), hull)
        pygame.draw.polygon(surf, (255, 140, 255), hull, 2)
        pygame.draw.rect(surf, (255, 80, 120), (10, 24, 4, 10))
        pygame.draw.rect(surf, (255, 80, 120), (34, 24, 4, 10))
        pygame.draw.circle(surf, (255, 230, 80), (24, 15), 5)
        return surf

    def update(self):
        if self.rect.centery < self.target_y:
            self.rect.y += self.vy
        else:
            self.rect.x += self.vx
            if self.rect.left <= 8:
                self.rect.left = 8
                self.vx = abs(self.vx)
            elif self.rect.right >= self.screen_width - 8:
                self.rect.right = self.screen_width - 8
                self.vx = -abs(self.vx)

    def try_shoot(self, now_ms):
        if self.rect.centery < self.target_y - 10:
            return None
        if now_ms - self.last_shot_ms >= self.fire_interval_ms:
            self.last_shot_ms = now_ms
            return EnemyBullet(self.rect.centerx, self.rect.bottom)
        return None


class EnemyBullet(pygame.sprite.Sprite):
    """Laser bullet fired downward by an enemy ship."""

    def __init__(self, x, y, screen_height=600):
        super().__init__()
        self.screen_height = screen_height
        self.image = pygame.Surface((8, 16))
        self.image.fill((255, 70, 110))
        self.rect = self.image.get_rect(midtop=(x, y))
        self.mask = pygame.mask.from_surface(self.image)
        self.speed_y = 6

    def update(self):
        self.rect.y += self.speed_y
        if self.rect.top > self.screen_height:
            self.kill()