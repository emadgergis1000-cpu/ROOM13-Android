import pygame
import random
import math
import sys

# ROOM 13 - final two-stage mobile horror edition
# Runs in Pydroid 3 with pygame. No external assets required.

pygame.init()
pygame.font.init()

W, H = 400, 800
screen = pygame.display.set_mode((W, H), pygame.SCALED | pygame.FULLSCREEN)
pygame.display.set_caption("ROOM 13")
clock = pygame.time.Clock()

# Colors
BLACK = (8, 7, 11)
PANEL = (18, 13, 21)
FLOOR = (61, 48, 51)
GRID = (91, 73, 75)
GOLD = (205, 155, 75)
GOLD_DARK = (105, 69, 38)
RED = (135, 18, 42)
RED_LIGHT = (202, 49, 66)
WHITE = (238, 226, 214)
MUTED = (174, 150, 135)
BLUE = (37, 104, 169)

font = pygame.font.Font(None, 24)
small = pygame.font.Font(None, 18)
big = pygame.font.Font(None, 42)
huge = pygame.font.Font(None, 58)

def txt(s, f, color, x, y, center=False):
    surf = f.render(s, True, color)
    rect = surf.get_rect()
    if center:
        rect.center = (x, y)
    else:
        rect.topleft = (x, y)
    screen.blit(surf, rect)

# Playfield and furniture
ROOM = pygame.Rect(34, 140, 332, 590)
furniture = [
    pygame.Rect(60, 205, 72, 48),
    pygame.Rect(270, 205, 78, 48),
    pygame.Rect(121, 335, 158, 34),
    pygame.Rect(60, 412, 66, 62),
    pygame.Rect(274, 412, 66, 62),
]
carpet = pygame.Rect(122, 372, 156, 132)

# Player
player = pygame.Rect(145, 555, 22, 30)
player_speed = 3.2
facing = "down"
walk_phase = 0.0
hearts = 3
has_key = False
game_state = "menu"
level = 1
stage = 1
level_name = "EASY"
message = ""
message_timer = 0
ghost_x, ghost_y = 330.0, 300.0
ghost_speed = 0.42
GHOST_DELAY = 240  # 4 seconds at 60 FPS

invuln = 0
key_rect = pygame.Rect(315, 625, 18, 18)
exit_rect = pygame.Rect(176, 684, 48, 28)
touch = {"up": False, "down": False, "left": False, "right": False}
buttons = {}
use_pressed = False

def make_button(name, rect, label):
    buttons[name] = (pygame.Rect(rect), label)

def setup_controls():
    # Keep every touch control fully inside the 400x800 phone display.
    make_button("up", (105, 735, 42, 31), "▲")
    make_button("left", (60, 768, 42, 31), "◀")
    make_button("down", (105, 768, 42, 31), "▼")
    make_button("right", (150, 768, 42, 31), "▶")
    make_button("use", (285, 744, 82, 55), "USE")

setup_controls()

def reset_game(chosen_level=None):
    global player, hearts, has_key, ghost_x, ghost_y, game_state, invuln, message, ghost_delay
    global level, level_name, ghost_speed, player_speed, stage, key_rect, exit_rect, furniture
    if chosen_level is not None:
        level = chosen_level
    settings = {
        1: ("EASY",   3, 3.4, 0.36, 300),
        2: ("MEDIUM", 3, 3.1, 0.58, 150),
        3: ("HARD",   2, 2.9, 0.86, 45),
    }
    level_name, hearts, player_speed, ghost_speed, ghost_delay = settings[level]
    stage = 1
    ROOM.topleft = (34, 140)
    ROOM.size = (332, 590)
    furniture = [
        pygame.Rect(60, 205, 72, 48), pygame.Rect(270, 205, 78, 48),
        pygame.Rect(121, 335, 158, 34), pygame.Rect(60, 412, 66, 62),
        pygame.Rect(274, 412, 66, 62),
    ]
    key_rect = pygame.Rect(315, 625, 18, 18)
    exit_rect = pygame.Rect(176, 684, 48, 28)
    player = pygame.Rect(145, 555, 22, 30)
    has_key = False
    ghost_x, ghost_y = 330.0, 300.0
    invuln = 150
    message = ""
    game_state = "playing"

def start_stage_two():
    global stage, player, has_key, key_rect, exit_rect, furniture
    global ghost_x, ghost_y, ghost_delay, invuln, message, message_timer
    stage = 2
    has_key = False
    player = pygame.Rect(185, 665, 22, 30)
    key_rect = pygame.Rect(72, 205, 18, 18)
    exit_rect = pygame.Rect(176, 150, 48, 28)
    furniture = [
        pygame.Rect(75, 260, 250, 34),
        pygame.Rect(55, 390, 115, 38),
        pygame.Rect(230, 500, 115, 38),
        pygame.Rect(95, 590, 210, 30),
    ]
    ghost_x, ghost_y = 200.0, 315.0
    ghost_delay = 180
    invuln = 150
    message = "STAGE 2: HOTEL CORRIDOR"
    message_timer = 140

def draw_furniture(r):
    pygame.draw.rect(screen, (24, 16, 19), r.move(4, 5), border_radius=5)
    pygame.draw.rect(screen, GOLD_DARK, r, border_radius=5)
    inner = r.inflate(-5, -5)
    pygame.draw.rect(screen, (93, 48, 39), inner, border_radius=4)
    pygame.draw.rect(screen, (221, 174, 97), r, 2, border_radius=5)
    pygame.draw.line(screen, (237, 191, 111), (r.left+5, r.top+4), (r.right-5, r.top+4), 1)

def draw_room():
    screen.fill(BLACK)
    pygame.draw.rect(screen, PANEL, (19, 32, 362, 110), border_radius=4)
    txt("ROOM 13", huge, RED_LIGHT, 46, 52)
    txt("FIND THE GOLDEN KEY" if stage == 1 else "FIND THE CORRIDOR KEY", font, WHITE, 202, 78)
    txt("KEY: " + ("YES" if has_key else "NO"), font, GOLD, 47, 112)
    txt(level_name, small, MUTED, 200, 120, True)
    txt("♥ " * hearts, font, RED_LIGHT, 307, 112)

    pygame.draw.rect(screen, (32, 26, 31), ROOM.inflate(8, 8), border_radius=4)
    pygame.draw.rect(screen, FLOOR, ROOM)
    for x in range(ROOM.left+2, ROOM.right, 44):
        pygame.draw.line(screen, GRID, (x, ROOM.top), (x, ROOM.bottom), 1)
    for y in range(ROOM.top+2, ROOM.bottom, 44):
        pygame.draw.line(screen, GRID, (ROOM.left, y), (ROOM.right, y), 1)
    pygame.draw.rect(screen, GOLD, ROOM, 3)
    pygame.draw.rect(screen, (119, 79, 46), ROOM.inflate(-7, -7), 1)

    if stage == 1:
        pygame.draw.rect(screen, (25, 13, 18), carpet.move(3, 5), border_radius=4)
        pygame.draw.rect(screen, RED, carpet, border_radius=4)
        pygame.draw.rect(screen, GOLD, carpet, 2, border_radius=4)
        for x in range(carpet.left+9, carpet.right-5, 18):
            pygame.draw.circle(screen, GOLD, (x, carpet.top+9), 1)
            pygame.draw.circle(screen, GOLD, (x, carpet.bottom-9), 1)
    else:
        pygame.draw.rect(screen, (77, 24, 39), (166, 145, 68, 580))
        pygame.draw.rect(screen, GOLD_DARK, (166, 145, 68, 580), 2)
        for lamp_y in (225, 365, 505, 645):
            pygame.draw.circle(screen, GOLD, (53, lamp_y), 6)
            pygame.draw.circle(screen, GOLD, (347, lamp_y), 6)

    for r in furniture:
        draw_furniture(r)

    # Exit door at bottom
    door_color = GOLD if has_key else (91, 65, 57)
    pygame.draw.rect(screen, (23, 14, 17), exit_rect.inflate(8, 8), border_radius=4)
    pygame.draw.rect(screen, door_color, exit_rect, border_radius=3)
    pygame.draw.rect(screen, (31, 22, 25), exit_rect.inflate(-6, -6), 2, border_radius=2)
    pygame.draw.circle(screen, WHITE if has_key else MUTED, (exit_rect.right-8, exit_rect.centery), 2)

    # Key
    if not has_key:
        pygame.draw.circle(screen, GOLD, key_rect.center, 7, 3)
        pygame.draw.line(screen, GOLD, (key_rect.centerx+5, key_rect.centery), (key_rect.right+8, key_rect.centery), 3)
        pygame.draw.line(screen, GOLD, (key_rect.right+3, key_rect.centery), (key_rect.right+3, key_rect.centery+5), 2)

def draw_player():
    # Original pixel-style character, animated without external files.
    if invuln > 0 and (invuln // 5) % 2 == 0:
        return
    bob = int(math.sin(walk_phase) * 1.5) if any(touch.values()) else 0
    x, y = player.centerx, player.centery + bob
    # shadow
    pygame.draw.ellipse(screen, (25, 18, 21), (x-13, player.bottom-4, 27, 9))
    # legs
    leg_shift = int(math.sin(walk_phase) * 2) if any(touch.values()) else 0
    pygame.draw.rect(screen, (28, 29, 39), (x-8, y+7, 6, 10+leg_shift), border_radius=2)
    pygame.draw.rect(screen, (28, 29, 39), (x+2, y+7, 6, 10-leg_shift), border_radius=2)
    # body and arms
    pygame.draw.rect(screen, BLUE, (x-10, y-5, 20, 17), border_radius=5)
    pygame.draw.rect(screen, (24, 68, 115), (x-10, y+3, 20, 8), border_radius=3)
    pygame.draw.rect(screen, (191, 135, 91), (x-13, y-2, 4, 10), border_radius=2)
    pygame.draw.rect(screen, (191, 135, 91), (x+9, y-2, 4, 10), border_radius=2)
    # head / hair
    pygame.draw.circle(screen, (198, 145, 105), (x, y-12), 9)
    pygame.draw.arc(screen, (57, 34, 28), (x-10, y-22, 20, 17), math.pi, 2*math.pi, 5)
    pygame.draw.rect(screen, (57, 34, 28), (x-9, y-20, 18, 5), border_radius=2)
    # face direction
    eye_dx = {"left":-3, "right":3, "up":0, "down":0}[facing]
    eye_y = y-13 if facing != "up" else y-15
    if facing != "up":
        pygame.draw.circle(screen, (25, 22, 22), (x-3+eye_dx, eye_y), 1)
        pygame.draw.circle(screen, (25, 22, 22), (x+3+eye_dx, eye_y), 1)

def draw_ghost():
    x, y = int(ghost_x), int(ghost_y)
    pygame.draw.ellipse(screen, (30, 24, 37), (x-14, y+13, 29, 8))
    pygame.draw.circle(screen, (133, 143, 166), (x, y), 14)
    pygame.draw.rect(screen, (133, 143, 166), (x-14, y-1, 28, 15), border_radius=5)
    for i in range(4):
        pygame.draw.circle(screen, (133, 143, 166), (x-10+i*7, y+13), 4)
    pygame.draw.circle(screen, (18, 18, 30), (x-5, y-1), 2)
    pygame.draw.circle(screen, (18, 18, 30), (x+5, y-1), 2)
    pygame.draw.ellipse(screen, (35, 20, 35), (x-4, y+5, 8, 6))
    pygame.draw.circle(screen, (235, 220, 218), (x-5, y-2), 1)
    pygame.draw.circle(screen, (235, 220, 218), (x+5, y-2), 1)

def draw_controls():
    for name, (r, label) in buttons.items():
        fill = (32, 26, 34) if name != "use" else (87, 22, 38)
        pygame.draw.rect(screen, fill, r, border_radius=9)
        pygame.draw.rect(screen, GOLD_DARK, r, 2, border_radius=9)
        txt(label, font, WHITE, r.centerx, r.centery, True)

def show_message(s):
    global message, message_timer
    message = s
    message_timer = 100

def collides(rect):
    if rect.left < ROOM.left+4 or rect.right > ROOM.right-4 or rect.top < ROOM.top+4 or rect.bottom > ROOM.bottom-4:
        return True
    return any(rect.colliderect(o) for o in furniture)

def move_player(dx, dy):
    global facing, walk_phase
    if dx:
        facing = "right" if dx > 0 else "left"
    elif dy:
        facing = "down" if dy > 0 else "up"
    if dx or dy:
        walk_phase += 0.32
    # axis-separated collision
    test = player.copy()
    test.x += round(dx)
    if not collides(test):
        player.x = test.x
    test = player.copy()
    test.y += round(dy)
    if not collides(test):
        player.y = test.y

def do_use():
    global has_key, game_state
    if not has_key and player.inflate(24, 24).colliderect(key_rect.inflate(8, 8)):
        has_key = True
        show_message("YOU FOUND THE GOLDEN KEY")
    elif player.inflate(20, 20).colliderect(exit_rect):
        if has_key:
            game_state = "won"
        else:
            show_message("THE DOOR IS LOCKED")

def draw_overlay(title, subtitle):
    shade = pygame.Surface((W, H), pygame.SRCALPHA)
    shade.fill((0, 0, 0, 185))
    screen.blit(shade, (0, 0))
    txt(title, huge, RED_LIGHT, W//2, 320, True)
    txt(subtitle, font, WHITE, W//2, 375, True)
    txt("TAP TO CONTINUE", small, GOLD, W//2, 430, True)

def draw_game():
    draw_room()
    draw_ghost()
    draw_player()
    draw_controls()
    if message_timer > 0:
        pygame.draw.rect(screen, (20, 13, 20), (35, 153, 330, 34), border_radius=5)
        txt(message, small, GOLD, 200, 170, True)

running = True
while running:
    dt = clock.tick(60)
    use_pressed = False
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                running = False
            if event.key in (pygame.K_SPACE, pygame.K_RETURN):
                use_pressed = True
        elif event.type == pygame.MOUSEBUTTONDOWN:
            pos = event.pos
            if game_state == "menu":
                if pygame.Rect(85, 365, 230, 62).collidepoint(pos):
                    reset_game(1)
                elif pygame.Rect(85, 445, 230, 62).collidepoint(pos):
                    reset_game(2)
                elif pygame.Rect(85, 525, 230, 62).collidepoint(pos):
                    reset_game(3)
            elif game_state == "won":
                if stage == 1:
                    start_stage_two()
                    game_state = "playing"
                else:
                    game_state = "final"
            elif game_state in ("lost", "final"):
                game_state = "menu"
            else:
                for name, (r, label) in buttons.items():
                    if r.collidepoint(pos):
                        if name == "use":
                            use_pressed = True
                        else:
                            touch[name] = True
        elif event.type == pygame.MOUSEBUTTONUP:
            touch = {k: False for k in touch}

    if game_state == "menu":
        screen.fill(BLACK)
        txt("ROOM 13", huge, RED_LIGHT, 200, 190, True)
        txt("THE HOTEL IS NOT EMPTY", font, WHITE, 200, 245, True)
        txt("CHOOSE DIFFICULTY", font, GOLD, 200, 315, True)
        level_buttons = [
            (pygame.Rect(85, 365, 230, 62), "1  EASY", (54, 95, 63)),
            (pygame.Rect(85, 445, 230, 62), "2  MEDIUM", (128, 83, 35)),
            (pygame.Rect(85, 525, 230, 62), "3  HARD", (126, 35, 48)),
        ]
        for r, label, color in level_buttons:
            pygame.draw.rect(screen, color, r, border_radius=9)
            pygame.draw.rect(screen, GOLD_DARK, r, 2, border_radius=9)
            txt(label, big, WHITE, r.centerx, r.centery, True)
        txt("FIND THE GOLDEN KEY AND ESCAPE", small, MUTED, 200, 630, True)
    elif game_state == "playing":
        keys = pygame.key.get_pressed()
        dx = (int(keys[pygame.K_RIGHT] or keys[pygame.K_d] or touch["right"]) -
              int(keys[pygame.K_LEFT] or keys[pygame.K_a] or touch["left"]))
        dy = (int(keys[pygame.K_DOWN] or keys[pygame.K_s] or touch["down"]) -
              int(keys[pygame.K_UP] or keys[pygame.K_w] or touch["up"]))
        if dx and dy:
            dx *= 0.7071
            dy *= 0.7071
        move_player(dx*player_speed, dy*player_speed)

        if use_pressed:
            do_use()
        if message_timer > 0:
            message_timer -= 1

        # Give the player a short head start, then let the ghost pursue.
        if ghost_delay > 0:
            ghost_delay -= 1
        else:
            vx, vy = player.centerx-ghost_x, player.centery-ghost_y
            dist = math.hypot(vx, vy)
            if dist > 1:
                ghost_x += vx/dist*ghost_speed
                ghost_y += vy/dist*ghost_speed

        if invuln > 0:
            invuln -= 1
        ghost_rect = pygame.Rect(int(ghost_x-11), int(ghost_y-12), 22, 27)
        if player.colliderect(ghost_rect) and invuln == 0:
            hearts -= 1
            invuln = 100
            # push player away from ghost
            pushx = player.centerx-ghost_x
            pushy = player.centery-ghost_y
            length = max(1, math.hypot(pushx, pushy))
            player.x += int(pushx/length*28)
            player.y += int(pushy/length*28)
            if hearts <= 0:
                game_state = "lost"

        draw_game()
    elif game_state == "won":
        draw_game()
        if stage == 1:
            draw_overlay("STAGE 1 CLEAR", "The hotel corridor awaits...")
        else:
            draw_overlay("YOU ESCAPED", "You survived the hotel!")
    elif game_state == "final":
        screen.fill(BLACK)
        txt("ROOM 13", huge, RED_LIGHT, 200, 280, True)
        txt("STAGE 2 COMPLETE", big, GOLD, 200, 370, True)
        txt("END OF THE TWO-STAGE EDITION", small, WHITE, 200, 430, True)
        txt("TAP TO RETURN", small, MUTED, 200, 475, True)
    elif game_state == "lost":
        draw_game()
        draw_overlay("GAME OVER", "The ghost caught you.")

    pygame.display.flip()

pygame.quit()
sys.exit()
