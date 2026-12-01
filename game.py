import pygame
from entities import EnemyShip, Meteorite, Player
from levels import (
    LEVEL_DURATION_SECONDS,
    LEVELS,
    ScrollingBackground,
    load_unlocked_level,
    save_unlocked_level,
)
from sound_fx import SoundManager

# Initialize Pygame
pygame.init()

# Screen dimensions
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Space Survival Invader - 4 Levels")

# Colors
WHITE = (255, 255, 255)
RED = (255, 65, 65)
BLUE = (65, 155, 255)
GREEN = (65, 235, 115)
YELLOW = (255, 225, 75)
GRAY = (145, 155, 175)

# Fonts and clock
font_title = pygame.font.SysFont(None, 52)
font = pygame.font.SysFont(None, 34)
font_small = pygame.font.SysFont(None, 24)
clock = pygame.time.Clock()

# Sound manager
sounds = SoundManager()

# Game states: "menu", "playing", "level_clear", "game_over", "victory"
state = "menu"
current_level = 1
unlocked_level = load_unlocked_level()
selected_menu_level = unlocked_level

# Players (Spaceships)
player1 = Player(300, 510, BLUE, SCREEN_WIDTH, SCREEN_HEIGHT)
player2 = Player(500, 510, GREEN, SCREEN_WIDTH, SCREEN_HEIGHT)

players = pygame.sprite.Group(player1, player2)
player_bullets = pygame.sprite.Group()
meteorites = pygame.sprite.Group()
enemies = pygame.sprite.Group()
enemy_bullets = pygame.sprite.Group()
all_sprites = pygame.sprite.Group(player1, player2)

# Custom spawn event
SPAWN_METEOR = pygame.USEREVENT + 1

# Match variables
score = 0
high_score = 0
paused = False
survived_ms = 0
last_active_ticks = pygame.time.get_ticks()
last_enemy_spawn_ms = 0
current_spawn_ms = 1000
background = ScrollingBackground(SCREEN_WIDTH, SCREEN_HEIGHT, LEVELS[1])


def format_time(seconds):
    mins = seconds // 60
    secs = seconds % 60
    return f"{mins:02d}:{secs:02d}"


def clear_dynamic_entities():
    for group in (player_bullets, meteorites, enemies, enemy_bullets):
        for sprite in group:
            sprite.kill()
        group.empty()


def start_level(level_num):
    global state, current_level, score, paused, survived_ms
    global last_active_ticks, last_enemy_spawn_ms, current_spawn_ms, background

    current_level = level_num
    cfg = LEVELS[current_level]
    background = ScrollingBackground(SCREEN_WIDTH, SCREEN_HEIGHT, cfg)

    clear_dynamic_entities()
    player1.reset(300, 510, speed=5)
    player2.reset(500, 510, speed=5)

    all_sprites.empty()
    all_sprites.add(player1, player2)

    score = 0
    paused = False
    survived_ms = 0
    now_ms = pygame.time.get_ticks()
    last_active_ticks = now_ms
    last_enemy_spawn_ms = now_ms

    current_spawn_ms = cfg["spawn_ms"]
    pygame.time.set_timer(SPAWN_METEOR, current_spawn_ms)
    state = "playing"


def trigger_game_over():
    global state, high_score, paused
    paused = False
    state = "game_over"
    sounds.play("damage")
    if score > high_score:
        high_score = score


def complete_current_level():
    global state, high_score, unlocked_level, paused
    paused = False
    if score > high_score:
        high_score = score

    if current_level < len(LEVELS):
        next_lvl = current_level + 1
        if next_lvl > unlocked_level:
            unlocked_level = next_lvl
            save_unlocked_level(unlocked_level)
        state = "level_clear"
    else:
        state = "victory"


def draw_menu():
    background.update()
    background.draw(screen)

    title_surf = font_title.render("SPACE SURVIVAL INVADER", True, YELLOW)
    screen.blit(title_surf, title_surf.get_rect(center=(SCREEN_WIDTH // 2, 75)))

    sub_surf = font_small.render(
        f"Survive {format_time(LEVEL_DURATION_SECONDS)} in each level to unlock the next one",
        True,
        WHITE,
    )
    screen.blit(sub_surf, sub_surf.get_rect(center=(SCREEN_WIDTH // 2, 120)))

    # Draw the 4 level selection cards
    for lvl in range(1, len(LEVELS) + 1):
        cfg = LEVELS[lvl]
        is_unlocked = lvl <= unlocked_level
        is_selected = lvl == selected_menu_level

        box_w, box_h = 540, 62
        box_x = (SCREEN_WIDTH - box_w) // 2
        box_y = 165 + (lvl - 1) * 76

        bg_box = (35, 55, 95) if is_unlocked else (35, 35, 45)
        border_col = YELLOW if is_selected else (cfg["accent_color"] if is_unlocked else GRAY)

        pygame.draw.rect(screen, bg_box, (box_x, box_y, box_w, box_h), border_radius=8)
        pygame.draw.rect(screen, border_col, (box_x, box_y, box_w, box_h), width=3 if is_selected else 1, border_radius=8)

        status_txt = "UNLOCKED" if is_unlocked else "LOCKED"
        status_col = GREEN if is_unlocked else RED

        left_label = font.render(cfg["name"], True, WHITE if is_unlocked else GRAY)
        right_label = font_small.render(status_txt, True, status_col)

        screen.blit(left_label, (box_x + 18, box_y + 18))
        screen.blit(right_label, (box_x + box_w - right_label.get_width() - 18, box_y + 22))

    help1 = font_small.render(
        "UP/DOWN arrows or keys 1-4 to select level  |  ENTER or SPACE to start",
        True,
        WHITE,
    )
    help2 = font_small.render(
        "P1: Arrows + SPACE (shoot)  |  P2: WASD + F (shoot)  |  M/N: P1 Speed  |  ESC: Pause",
        True,
        YELLOW,
    )
    screen.blit(help1, help1.get_rect(center=(SCREEN_WIDTH // 2, 515)))
    screen.blit(help2, help2.get_rect(center=(SCREEN_WIDTH // 2, 545)))


# Main game loop
running = True
while running:
    clock.tick(60)
    now_ms = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            if state == "menu":
                if event.key == pygame.K_UP:
                    selected_menu_level = (selected_menu_level - 2) % len(LEVELS) + 1
                elif event.key == pygame.K_DOWN:
                    selected_menu_level = selected_menu_level % len(LEVELS) + 1
                elif event.key in (pygame.K_1, pygame.K_KP1):
                    selected_menu_level = 1
                elif event.key in (pygame.K_2, pygame.K_KP2):
                    selected_menu_level = 2
                elif event.key in (pygame.K_3, pygame.K_KP3):
                    selected_menu_level = 3
                elif event.key in (pygame.K_4, pygame.K_KP4):
                    selected_menu_level = 4
                elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    if selected_menu_level <= unlocked_level:
                        start_level(selected_menu_level)
                    else:
                        sounds.play("damage")

            elif state == "playing":
                # Pause game with ESC
                if event.key == pygame.K_ESCAPE:
                    paused = not paused
                    last_active_ticks = now_ms

                # Change Player 1 speed with M and N
                if event.key == pygame.K_m and player1.speed < 12:
                    player1.speed += 1
                elif event.key == pygame.K_n and player1.speed > 2:
                    player1.speed -= 1

                # Shoot bullets when not paused
                if not paused:
                    if event.key == pygame.K_SPACE:
                        bullet = player1.shoot(now_ms)
                        if bullet:
                            player_bullets.add(bullet)
                            all_sprites.add(bullet)
                            sounds.play("shoot")
                    elif event.key == pygame.K_f:
                        bullet = player2.shoot(now_ms)
                        if bullet:
                            player_bullets.add(bullet)
                            all_sprites.add(bullet)
                            sounds.play("shoot")

            elif state == "game_over":
                if event.key == pygame.K_r:
                    start_level(current_level)
                elif event.key == pygame.K_ESCAPE:
                    selected_menu_level = unlocked_level
                    state = "menu"

            elif state == "level_clear":
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_SPACE):
                    next_lvl = min(len(LEVELS), current_level + 1)
                    selected_menu_level = next_lvl
                    start_level(next_lvl)
                elif event.key == pygame.K_ESCAPE:
                    selected_menu_level = unlocked_level
                    state = "menu"

            elif state == "victory":
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_r):
                    selected_menu_level = 1
                    start_level(1)
                elif event.key == pygame.K_ESCAPE:
                    selected_menu_level = unlocked_level
                    state = "menu"

        # Spawn meteorites periodically
        if event.type == SPAWN_METEOR and state == "playing" and not paused:
            cfg = LEVELS[current_level]
            meteor = Meteorite(
                SCREEN_WIDTH,
                SCREEN_HEIGHT,
                tier=3,
                speed_min=cfg["meteor_speed_min"],
                speed_max=cfg["meteor_speed_max"],
            )
            meteorites.add(meteor)
            all_sprites.add(meteor)
            score += 1

            # Increase difficulty every 10 points
            if score % 10 == 0:
                current_spawn_ms = max(cfg["min_spawn_ms"], current_spawn_ms - 50)
                pygame.time.set_timer(SPAWN_METEOR, current_spawn_ms)

    # --- LOGIC AND DRAWING ---
    if state == "menu":
        draw_menu()

    elif state == "playing":
        cfg = LEVELS[current_level]

        if not paused:
            survived_ms += now_ms - last_active_ticks
            last_active_ticks = now_ms

            background.update()

            keys = pygame.key.get_pressed()
            player1.update(keys, pygame.K_UP, pygame.K_DOWN, pygame.K_LEFT, pygame.K_RIGHT)
            player2.update(keys, pygame.K_w, pygame.K_s, pygame.K_a, pygame.K_d)

            # Continuous shooting while holding the fire key
            if keys[pygame.K_SPACE]:
                b1 = player1.shoot(now_ms)
                if b1:
                    player_bullets.add(b1)
                    all_sprites.add(b1)
                    sounds.play("shoot")
            if keys[pygame.K_f]:
                b2 = player2.shoot(now_ms)
                if b2:
                    player_bullets.add(b2)
                    all_sprites.add(b2)
                    sounds.play("shoot")

            # Spawn enemy ships
            if now_ms - last_enemy_spawn_ms >= cfg["enemy_spawn_ms"]:
                last_enemy_spawn_ms = now_ms
                enemy = EnemyShip(
                    SCREEN_WIDTH,
                    speed_x=cfg["enemy_speed_x"],
                    fire_interval_ms=cfg["enemy_fire_ms"],
                )
                enemies.add(enemy)
                all_sprites.add(enemy)

            player_bullets.update()
            meteorites.update()
            enemies.update()
            enemy_bullets.update()

            # Enemy ships fire downward
            for enemy in enemies:
                eb = enemy.try_shoot(now_ms)
                if eb:
                    enemy_bullets.add(eb)
                    all_sprites.add(eb)

            # Accurate mask collisions: player bullets vs meteorites (extra points + split)
            bullet_hits = pygame.sprite.groupcollide(
                player_bullets, meteorites, True, False, pygame.sprite.collide_mask
            )
            for _bullet, hit_meteors in bullet_hits.items():
                for meteor in hit_meteors:
                    if not meteor.alive():
                        continue
                    score += meteor.points_value
                    sounds.play("explosion")
                    children = meteor.split(cfg["meteor_speed_min"], cfg["meteor_speed_max"])
                    for child in children:
                        meteorites.add(child)
                        all_sprites.add(child)
                    meteor.kill()

            # Accurate mask collisions: player bullets vs enemy ships
            enemy_hits = pygame.sprite.groupcollide(
                player_bullets, enemies, True, True, pygame.sprite.collide_mask
            )
            for _bullet, hit_enemies in enemy_hits.items():
                for enemy in hit_enemies:
                    score += enemy.points_value
                    sounds.play("explosion")

            # Accurate mask collisions: players vs meteorites, enemy ships, or enemy bullets
            hit_by_meteor = pygame.sprite.groupcollide(players, meteorites, False, False, pygame.sprite.collide_mask)
            hit_by_enemy = pygame.sprite.groupcollide(players, enemies, False, False, pygame.sprite.collide_mask)
            hit_by_ebullet = pygame.sprite.groupcollide(players, enemy_bullets, False, True, pygame.sprite.collide_mask)

            if hit_by_meteor or hit_by_enemy or hit_by_ebullet:
                trigger_game_over()

            # Check 90 seconds (1 minute 30 seconds) level completion
            if state == "playing" and (survived_ms // 1000) >= LEVEL_DURATION_SECONDS:
                complete_current_level()
        else:
            last_active_ticks = now_ms

        background.draw(screen)
        all_sprites.draw(screen)

        elapsed_sec = min(LEVEL_DURATION_SECONDS, survived_ms // 1000)
        remaining_sec = max(0, LEVEL_DURATION_SECONDS - elapsed_sec)

        hud_lines = [
            (f"{cfg['name']}  |  Goal: {format_time(LEVEL_DURATION_SECONDS)}", YELLOW, 10),
            (f"Score: {score}   |   High Score: {high_score}", WHITE, 36),
            (f"Time: {format_time(elapsed_sec)}  (Remaining: {format_time(remaining_sec)})", WHITE, 62),
            (f"P1 Speed (M/N): {player1.speed}  |  Fire: P1=SPACE, P2=F", BLUE, 88),
        ]
        for text, col, y_pos in hud_lines:
            surf = font_small.render(text, True, col)
            screen.blit(surf, (12, y_pos))

        if paused:
            p_text = font.render("PAUSE (M/N for speed  |  ESC to resume)", True, RED)
            screen.blit(p_text, p_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))

    elif state == "game_over":
        background.draw(screen)
        all_sprites.draw(screen)

        t1 = font_title.render("GAME OVER", True, RED)
        t2 = font.render(f"Final Score: {score}  |  High Score: {high_score}", True, WHITE)
        t3 = font_small.render("Press 'R' to retry level  |  'ESC' to return to menu", True, YELLOW)

        screen.blit(t1, t1.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 55)))
        screen.blit(t2, t2.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))
        screen.blit(t3, t3.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 48)))

    elif state == "level_clear":
        background.draw(screen)

        t1 = font_title.render(f"{LEVELS[current_level]['name']} CLEARED!", True, GREEN)
        t2 = font.render(f"You survived 01:30  |  Score: {score}", True, WHITE)
        t3 = font_small.render(
            f"Level {current_level + 1} unlocked! Press ENTER to continue or ESC for menu",
            True,
            YELLOW,
        )

        screen.blit(t1, t1.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 55)))
        screen.blit(t2, t2.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))
        screen.blit(t3, t3.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 48)))

    elif state == "victory":
        background.draw(screen)

        t1 = font_title.render("ALL 4 LEVELS COMPLETED!", True, YELLOW)
        t2 = font.render(f"Final Score: {score}  |  High Score: {high_score}", True, GREEN)
        t3 = font_small.render("Press ENTER or 'R' to play from Level 1  |  'ESC' for menu", True, WHITE)

        screen.blit(t1, t1.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 55)))
        screen.blit(t2, t2.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)))
        screen.blit(t3, t3.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 48)))

    pygame.display.flip()

pygame.quit()