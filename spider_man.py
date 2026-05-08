try:
    import pygame
except Exception:
    print("pygame is required to run this script. Install with: pip install pygame")
    if __name__ == "__main__":
        raise SystemExit(1)
    else:
        pygame = None
import sys
import random

"""
Spider-Man (simple kid-friendly Pygame mini-game)

Controls:
- Arrow keys: move left/right/up (up to jump)
- S / D : punch (left / right)
- W / E : kick (left / right)
- V / B : shoot web (V shoots left, B shoots right)

Goal: hit or web robbers. Buildings in the backdrop. Simple score shown.

This file is self-contained and uses simple shapes so no images are required.
"""

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Spider-Man')
clock = pygame.time.Clock()

# Colors
BG = (25, 30, 40)
BUILDING = (80, 80, 100)
WINDOW = (220, 220, 140)
SPIDEY = (200, 0, 60)
WEB_COLOR = (200, 200, 255)
ROBBER_COLOR = (30, 30, 30)
UI_COLOR = (240, 240, 240)

# Player physics
player = pygame.Rect(WIDTH//2 - 16, HEIGHT - 120, 32, 48)
vel_x = 0
vel_y = 0
speed = 5
gravity = 0.8
jumping = False
on_ground = True

# Attack settings
punch_cooldown = 300  # ms
kick_cooldown = 400
last_punch = 0
last_kick = 0
punch_range = 36
kick_range = 48

# Webs (projectiles)
webs = []  # each: {'rect','dir','speed'}
web_speed = 8
web_cooldown = 400
last_web = 0

# Robbers
robbers = []  # each: {'rect','speed','dir'}
robber_spawn_timer = 0
robber_spawn_interval = 1200

# Buildings backdrop
buildings = []
for x in range(0, WIDTH, 120):
    h = random.randint(160, 420)
    buildings.append({'x': x, 'w': 100, 'h': h, 'y': HEIGHT - h})
# rooftop robbers (some robbers sit on building roofs)
rooftop_robbers = []  # each: {'rect','dir','speed','building_idx'}

# populate some rooftop robbers
for i, b in enumerate(buildings):
    if random.random() < 0.25:
        rx = b['x'] + random.randint(8, b['w'] - 28)
        ry = b['y'] - 28
        rrect = pygame.Rect(rx, ry, 28, 28)
        rooftop_robbers.append({'rect': rrect, 'dir': random.choice([-1, 1]), 'speed': random.uniform(0.6, 1.6), 'building_idx': i})


# Score / stats
score = 0
# Lives: player has 1000 lives (requested)
lives = 1000
# invulnerability after taking a hit (ms)
last_hit = 0
invuln_cooldown = 800
# extra invulnerability window (used for dodge)
invulnerable_until = 0

# Dodge (T) settings
last_dodge = 0
dodge_cooldown = 700  # ms between dodges
dodge_duration = 220  # ms of dodge duration (invulnerable)
dodge_distance = 48   # instant dash distance when dodging


# Robber attacks (projectiles they throw)
robber_attacks = []  # each: {'rect','dir','speed'}

# Bosses
bosses = []  # each: {'rect','hp','dir','speed','attack_timer'}
boss_attacks = []
boss_spawn_timer = 0
boss_spawn_interval = 22000  # ms
# whether we've already spawned the special score-based boss
score_boss_spawned = False
# last score where a Venom was spawned (to avoid repeated spawns on same score)
last_venom_spawn_score = -1
# whether we've spawned the Winged-Venom special boss
winged_spawned = False

# Suits (10 choices) including a Venom suit
suits = [
    {'name': 'Classic Red', 'color': (200, 0, 60)},
    {'name': 'Blue', 'color': (60, 120, 200)},
    {'name': 'Green', 'color': (60, 180, 80)},
    {'name': 'Purple', 'color': (140, 60, 180)},
    {'name': 'Yellow', 'color': (220, 200, 60)},
    {'name': 'Orange', 'color': (220, 120, 20)},
    {'name': 'Pink', 'color': (240, 120, 170)},
    {'name': 'Cyan', 'color': (80, 220, 200)},
    {'name': 'Gray', 'color': (150, 150, 150)},
    {'name': 'Venom', 'color': (20, 20, 20)},
]
selected_suit = 0

font = pygame.font.SysFont(None, 28)
bigfont = pygame.font.SysFont(None, 48)


def draw_buildings():
    """Draw simple buildings with windows across the background."""
    for b in buildings:
        # front face
        pygame.draw.rect(screen, BUILDING, (b['x'], b['y'], b['w'], b['h']))
        # draw a simple 3D top (roof) and right-side face to give depth
        depth = 12
        top_rect = pygame.Rect(b['x'], b['y'] - depth, b['w'], depth)
        pygame.draw.rect(screen, (BUILDING[0] + 20, BUILDING[1] + 20, BUILDING[2] + 20), top_rect)
        # right side
        right_poly = [(b['x'] + b['w'], b['y']), (b['x'] + b['w'] + depth, b['y'] - depth), (b['x'] + b['w'] + depth, b['y'] + b['h'] - depth), (b['x'] + b['w'], b['y'] + b['h'])]
        pygame.draw.polygon(screen, (BUILDING[0] - 10 if BUILDING[0] > 20 else BUILDING[0], BUILDING[1] - 10 if BUILDING[1] > 20 else BUILDING[1], BUILDING[2] - 10 if BUILDING[2] > 20 else BUILDING[2]), right_poly)
        # windows on front face
        for wy in range(b['y'] + 10, b['y'] + b['h'] - 20, 28):
            for wx in range(b['x'] + 8, b['x'] + b['w'] - 20, 28):
                if random.random() < 0.85:
                    pygame.draw.rect(screen, WINDOW, (wx, wy, 14, 18))
        # small detail: roof hatch
        pygame.draw.rect(screen, (BUILDING[0] + 40, BUILDING[1] + 40, BUILDING[2] + 40), (b['x'] + b['w']//2 - 10, b['y'] - depth + 4, 20, 10))


def spawn_robber():
    """Spawn a robber at an edge walking horizontally."""
    side = random.choice(['left', 'right'])
    y = HEIGHT - 80
    if side == 'left':
        r = pygame.Rect(-20, y, 28, 40)
        dir = 1
    else:
        r = pygame.Rect(WIDTH + 20, y, 28, 40)
        dir = -1
    speed = random.uniform(1.5, 3.0)
    robbers.append({'rect': r, 'dir': dir, 'speed': speed})


def spawn_boss(force_type=None):
    """Spawn a boss enemy with more HP and heavier attacks.

    If force_type is provided (e.g. 'Venom'), spawn that type specifically.
    """
    # choose boss type first so we can size them appropriately
    if force_type:
        btype = force_type
    else:
        choices = ['Normal', 'Venom', 'Kraven', 'Sandman', 'Scorpion', 'Lizard']
        weights = [0.40, 0.18, 0.12, 0.08, 0.12, 0.10]
        btype = random.choices(choices, weights=weights, k=1)[0]

    # size and placement by type (make Lizard and Winged-Venom large)
    if btype == 'Winged-Venom':
        w, h = 200, 120
    elif btype == 'Lizard':
        w, h = 220, 140
    elif btype == 'Venom':
        w, h = 160, 100
    elif btype == 'Sandman':
        w, h = 180, 110
    elif btype == 'Kraven':
        w, h = 140, 100
    elif btype == 'Scorpion':
        w, h = 120, 80
    else:
        w, h = 120, 80

    side = random.choice(['left', 'right'])
    y = HEIGHT - (h + 20)
    if side == 'left':
        r = pygame.Rect(-w, y, w, h)
        dir = 1
    else:
        r = pygame.Rect(WIDTH + w, y, w, h)
        dir = -1

    # set HP and speed by type (Lizard stronger, Winged-Venom strongest)
    if btype == 'Winged-Venom':
        hp = random.randint(30, 44)
        speed = random.uniform(0.6, 1.2)
    elif btype == 'Venom':
        hp = random.randint(18, 26)
        speed = random.uniform(0.6, 1.2)
    elif btype == 'Kraven':
        hp = random.randint(12, 18)
        speed = random.uniform(1.2, 1.8)
    elif btype == 'Sandman':
        hp = random.randint(20, 30)
        speed = random.uniform(0.5, 1.0)
    elif btype == 'Scorpion':
        hp = random.randint(12, 18)
        speed = random.uniform(1.5, 2.2)
    elif btype == 'Lizard':
        hp = random.randint(28, 40)
        speed = random.uniform(0.8, 1.4)
    else:
        hp = random.randint(8, 14)
        speed = random.uniform(1.0, 2.0)

    bosses.append({'rect': r, 'hp': hp, 'max_hp': hp, 'type': btype, 'dir': dir, 'speed': speed, 'attack_timer': pygame.time.get_ticks() + 500})


def draw_player():
    # draw a stronger, chunkier Spider-Man: circular head + thicker torso/limbs
    try:
        color = suits[selected_suit]['color']
    except Exception:
        color = SPIDEY

    # Head: a circle near the top of the player rect (made larger per request)
    head_radius = max(16, player.width // 2)
    head_center = (player.centerx, player.y + head_radius)
    pygame.draw.circle(screen, color, head_center, head_radius)

    # Stronger torso: a slightly wider rectangle below the head
    torso_w = player.width + 8
    torso_h = max(18, player.height - (head_radius + 10))
    torso_x = player.centerx - torso_w // 2
    torso_y = player.y + head_radius + 4
    torso = pygame.Rect(torso_x, torso_y, torso_w, torso_h)
    pygame.draw.rect(screen, color, torso)

    # Arms: thicker and attached to the torso
    arm_w, arm_h = 10, torso_h - 6
    left_arm = pygame.Rect(torso.x - arm_w, torso.y + 4, arm_w, arm_h)
    right_arm = pygame.Rect(torso.right, torso.y + 4, arm_w, arm_h)
    pygame.draw.rect(screen, color, left_arm)
    pygame.draw.rect(screen, color, right_arm)

    # Legs: chunkier legs under the torso
    leg_w, leg_h = 14, 22
    left_leg = pygame.Rect(torso.x + 6, torso.bottom - 2, leg_w, leg_h)
    right_leg = pygame.Rect(torso.right - 6 - leg_w, torso.bottom - 2, leg_w, leg_h)
    pygame.draw.rect(screen, color, left_leg)
    pygame.draw.rect(screen, color, right_leg)

    # Eyes on the head (white, small slits)
    eye_y = player.y + head_radius - 2
    pygame.draw.ellipse(screen, (255,255,255), (head_center[0] - head_radius//2 - 2, eye_y - 3, 8, 6))
    pygame.draw.ellipse(screen, (255,255,255), (head_center[0] + head_radius//2 - 6, eye_y - 3, 8, 6))

    # spider emblem on the chest: white for Venom suit, black for others
    try:
        suit_name = suits[selected_suit]['name']
    except Exception:
        suit_name = ''
    emblem_color = (255, 255, 255) if suit_name == 'Venom' else (10, 10, 10)
    # emblem positioned roughly at torso center
    emblem_cx = torso.centerx
    emblem_cy = torso.y + torso.h // 2
    # body and head
    pygame.draw.circle(screen, emblem_color, (emblem_cx, emblem_cy + 4), 6)
    pygame.draw.circle(screen, emblem_color, (emblem_cx, emblem_cy - 6), 4)
    # legs: simple lines (4 per side)
    leg_offsets = [(-12, -2), (-14, 6), (-12, 14), (-8, 22)]
    for ox, oy in leg_offsets:
        pygame.draw.line(screen, emblem_color, (emblem_cx + ox, emblem_cy + oy), (emblem_cx - 2, emblem_cy + 4), 2)
        pygame.draw.line(screen, emblem_color, (emblem_cx - ox, emblem_cy + oy), (emblem_cx + 2, emblem_cy + 4), 2)

    # tiny web-shooter marks on the wrists (visual cue)
    pygame.draw.rect(screen, (180, 180, 255), (left_arm.x + left_arm.width - 4, left_arm.y + left_arm.height - 8, 6, 6))
    pygame.draw.rect(screen, (180, 180, 255), (right_arm.x + 0, right_arm.y + right_arm.height - 8, 6, 6))


def handle_attacks(now):
    global last_punch, last_kick, score, last_web, caught, bosses, rooftop_robbers
    # Punch (S = left punch, D = right punch)
    keys = pygame.key.get_pressed()
    # left punch
    if keys[pygame.K_s] and now - last_punch >= punch_cooldown:
        last_punch = now
        hit_box = pygame.Rect(player.x - punch_range, player.y + 10, punch_range, 20)
        # check ground robbers
        for rob in robbers[:]:
            if hit_box.colliderect(rob['rect']):
                try:
                    robbers.remove(rob)
                except ValueError:
                    pass
                score += 1
        # check rooftop robbers as well
        for rob in rooftop_robbers[:]:
            if hit_box.colliderect(rob['rect']):
                try:
                    rooftop_robbers.remove(rob)
                except ValueError:
                    pass
                score += 1
    # right punch
    if keys[pygame.K_d] and now - last_punch >= punch_cooldown:
        last_punch = now
        hit_box = pygame.Rect(player.right, player.y + 10, punch_range, 20)
        for rob in robbers[:]:
            if hit_box.colliderect(rob['rect']):
                try:
                    robbers.remove(rob)
                except ValueError:
                    pass
                score += 1
        for rob in rooftop_robbers[:]:
            if hit_box.colliderect(rob['rect']):
                try:
                    rooftop_robbers.remove(rob)
                except ValueError:
                    pass
                score += 1

    # Kicks (W/E)
    if keys[pygame.K_w] and now - last_kick >= kick_cooldown:
        last_kick = now
        hit_box = pygame.Rect(player.x - kick_range, player.y + 8, kick_range, 24)
        for rob in robbers[:]:
            if hit_box.colliderect(rob['rect']):
                try:
                    robbers.remove(rob)
                except ValueError:
                    pass
                score += 1
        for rob in rooftop_robbers[:]:
            if hit_box.colliderect(rob['rect']):
                try:
                    rooftop_robbers.remove(rob)
                except ValueError:
                    pass
                score += 1
    if keys[pygame.K_e] and now - last_kick >= kick_cooldown:
        last_kick = now
        hit_box = pygame.Rect(player.right, player.y + 8, kick_range, 24)
        for rob in robbers[:]:
            if hit_box.colliderect(rob['rect']):
                try:
                    robbers.remove(rob)
                except ValueError:
                    pass
                score += 1
        for rob in rooftop_robbers[:]:
            if hit_box.colliderect(rob['rect']):
                try:
                    rooftop_robbers.remove(rob)
                except ValueError:
                    pass
                score += 1

    # Webs (V left, B right)
    if keys[pygame.K_v] and now - last_web >= web_cooldown:
        last_web = now
        wr = pygame.Rect(player.x - 8, player.y + 12, 8, 8)
        webs.append({'rect': wr, 'dir': -1, 'speed': web_speed})
    if keys[pygame.K_b] and now - last_web >= web_cooldown:
        last_web = now
        wr = pygame.Rect(player.right, player.y + 12, 8, 8)
        webs.append({'rect': wr, 'dir': 1, 'speed': web_speed})

    # webs can hit bosses too
    for w in webs[:]:
        for boss in bosses[:]:
            if w['rect'].colliderect(boss['rect']):
                boss['hp'] -= 1
                try:
                    webs.remove(w)
                except ValueError:
                    pass
                if boss['hp'] <= 0:
                    try:
                        bosses.remove(boss)
                    except ValueError:
                        pass
                    score += 5
                break


def game_loop():
    global vel_x, vel_y, jumping, on_ground, robber_spawn_timer, score, lives, last_hit, boss_spawn_timer, score_boss_spawned, last_venom_spawn_score, winged_spawned, rooftop_robbers, invulnerable_until, last_dodge
    # roof state
    on_roof = False
    roof_building = None
    running = True
    robber_spawn_timer = pygame.time.get_ticks() + 800
    while running:
        dt = clock.tick(60)
        now = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    # toggle mounting/dismounting a building roof
                    if not on_roof:
                        # try to mount the building under player center
                        pcx = player.centerx
                        for i, b in enumerate(buildings):
                            if b['x'] - 6 <= pcx <= b['x'] + b['w'] + 6:
                                on_roof = True
                                roof_building = i
                                # snap player to roof
                                player.y = b['y'] - player.height
                                vel_y = 0
                                break
                    else:
                        # dismount: drop off building
                        if roof_building is not None:
                            b = buildings[roof_building]
                            on_roof = False
                            roof_building = None
                            # step off to the side slightly so player falls
                            player.y = b['y'] - player.height - 1

        # Movement input
        keys = pygame.key.get_pressed()
        vel_x = 0
        if keys[pygame.K_LEFT]:
            vel_x = -speed
        if keys[pygame.K_RIGHT]:
            vel_x = speed
        # if on_roof, keep player on roof y and do not apply jumping/gravity
        if 'on_roof' in locals() and on_roof:
            # move horizontally over the roof, constrain within roof bounds
            if roof_building is not None:
                b = buildings[roof_building]
                player.x += vel_x
                # constrain horizontally to roof
                player.x = max(b['x'], min(b['x'] + b['w'] - player.width, player.x))
                # keep vertically on roof
                player.y = b['y'] - player.height
                vel_y = 0
        else:
            if keys[pygame.K_UP] and on_ground:
                vel_y = -12
                jumping = True
                on_ground = False

        # Apply motion when not on roof
        if not ('on_roof' in locals() and on_roof):
            player.x += vel_x
            # gravity
            vel_y += gravity
            player.y += vel_y

        # ground collision
        if player.bottom >= HEIGHT - 40:
            player.bottom = HEIGHT - 40
            vel_y = 0
            on_ground = True

        # keep inside screen horizontally
        player.x = max(0, min(WIDTH - player.width, player.x))

        # Spawn robbers
        if now >= robber_spawn_timer:
            robber_spawn_timer = now + robber_spawn_interval
            spawn_robber()

        # Update robbers
        for rob in robbers[:]:
            rob['rect'].x += int(rob['dir'] * rob['speed'])
            # sometimes robbers fight back by throwing small objects toward the player
            if random.random() < 0.004:
                rx = rob['rect'].centerx
                ry = rob['rect'].y + 10
                dir_to_player = 1 if player.centerx > rx else -1
                arect = pygame.Rect(rx, ry, 6, 6)
                robber_attacks.append({'rect': arect, 'dir': dir_to_player, 'speed': random.uniform(3.5, 5.5)})

            # melee collision with player: robbers can hit the player when they touch
            if rob['rect'].colliderect(player):
                # respect dodge invulnerability window as well as hit cooldown
                if now >= invulnerable_until and now - last_hit >= invuln_cooldown:
                    last_hit = now
                    lives -= 1
                    # small knockback away from robber
                    try:
                        player.x += 20 * rob['dir']
                    except Exception:
                        pass

            # remove if offscreen far
            if rob['rect'].right < -60 or rob['rect'].left > WIDTH + 60:
                robbers.remove(rob)

        # Update rooftop robbers: patrol across the roof and occasionally drop to the ground
        for r in rooftop_robbers[:]:
            bidx = r.get('building_idx')
            if bidx is None or bidx < 0 or bidx >= len(buildings):
                rooftop_robbers.remove(r)
                continue
            b = buildings[bidx]
            r['rect'].x += int(r['dir'] * r['speed'])
            # stay within roof bounds
            if r['rect'].left < b['x']:
                r['rect'].left = b['x']
                r['dir'] *= -1
            if r['rect'].right > b['x'] + b['w']:
                r['rect'].right = b['x'] + b['w']
                r['dir'] *= -1

            # small chance to jump down and become a ground robber
            if random.random() < 0.0015:
                # spawn as a ground robber at edge of building
                ground_r = pygame.Rect(r['rect'].x, b['y'] + b['h'] - 40, 28, 40)
                robbers.append({'rect': ground_r, 'dir': r['dir'], 'speed': random.uniform(1.5, 3.0)})
                try:
                    rooftop_robbers.remove(r)
                except ValueError:
                    pass
            # occasional ranged attack from rooftop robber: spawn a falling/diagonal projectile
            # each rooftop robber keeps a 'next_attack' timestamp to stagger attacks
            na = r.get('next_attack', 0)
            if now >= na:
                # spawn a small projectile aimed roughly at the player's current x
                rx = r['rect'].centerx
                ry = r['rect'].bottom
                dir_to_player = 1 if player.centerx > rx else -1
                # give the projectile a downward component (vy) and a horizontal dir
                arect = pygame.Rect(rx, ry, 6, 6)
                robber_attacks.append({'rect': arect, 'dir': dir_to_player, 'speed': random.uniform(2.5, 4.5), 'vy': random.uniform(2.5, 5.0)})
                # schedule next attack for this rooftop robber
                r['next_attack'] = now + random.randint(900, 3200)

        # possibly spawn a boss occasionally
        # spawn a special Venom boss once when player reaches score 50 (legacy)
        if score >= 50 and not score_boss_spawned:
            spawn_boss(force_type='Venom')
            score_boss_spawned = True

        # spawn a Venom boss every time the player's score hits a multiple of 10
        if score >= 10 and score % 10 == 0 and last_venom_spawn_score != score:
            spawn_boss(force_type='Venom')
            last_venom_spawn_score = score

        # spawn Winged-Venom at score 90 (one-time special)
        if score >= 90 and not winged_spawned:
            spawn_boss(force_type='Winged-Venom')
            winged_spawned = True

        # time-based spawn as fallback
        if now >= boss_spawn_timer:
            # small chance or controlled interval
            if random.random() < 0.6:  # increase chance when timer reached
                spawn_boss()
            boss_spawn_timer = now + boss_spawn_interval

        # Update bosses
        for boss in bosses[:]:
            boss['rect'].x += int(boss['dir'] * boss['speed'])
            # boss attacks more frequently
            if now >= boss['attack_timer']:
                # schedule next attack sooner for Venom or a bit later for normal
                if boss.get('type') == 'Venom':
                    boss['attack_timer'] = now + random.randint(500, 1000)
                else:
                    boss['attack_timer'] = now + random.randint(800, 1400)

                bx = boss['rect'].centerx
                by = boss['rect'].y + 12
                bdir = 1 if player.centerx > bx else -1
                # Venom attacks can be web-like projectiles sometimes
                # Venom and Winged-Venom attacks can be web-like projectiles; Winged-Venom uses them more
                is_web = False
                btype = boss.get('type')
                if btype == 'Winged-Venom':
                    if random.random() < 0.75:
                        is_web = True
                elif btype == 'Venom':
                    if random.random() < 0.45:
                        is_web = True

                # size and speed tweaks
                if btype == 'Winged-Venom':
                    brect = pygame.Rect(bx, by, 14, 14)
                    bspeed = random.uniform(6.5, 9.0)
                elif btype == 'Venom':
                    brect = pygame.Rect(bx, by, 12, 12)
                    bspeed = random.uniform(5.5, 8.5)
                else:
                    brect = pygame.Rect(bx, by, 10, 10)
                    bspeed = random.uniform(4.5, 7.5)
                boss_attacks.append({'rect': brect, 'dir': bdir, 'speed': bspeed, 'source': boss.get('type'), 'is_web': is_web})

                # Venom occasionally spawns small symbiote minions
                if boss.get('type') == 'Venom' and random.random() < 0.25:
                    mx = boss['rect'].centerx + (boss['dir'] * 30)
                    my = boss['rect'].y + boss['rect'].height - 10
                    mrect = pygame.Rect(mx, my, 18, 24)
                    # spawn as a fast small robber-like minion
                    robbers.append({'rect': mrect, 'dir': boss['dir'] * -1, 'speed': random.uniform(2.5, 4.0)})

            # boss melee collision
            if boss['rect'].colliderect(player):
                # respect dodge invulnerability window as well as hit cooldown
                if now >= invulnerable_until and now - last_hit >= invuln_cooldown:
                    last_hit = now
                    # Venom hurts more on contact
                    if boss.get('type') == 'Venom':
                        lives -= 6
                    else:
                        lives -= 2  # bosses hurt more

            # remove boss if offscreen far
            if boss['rect'].right < -160 or boss['rect'].left > WIDTH + 160:
                try:
                    bosses.remove(boss)
                except ValueError:
                    pass

        # handle attacks and webs
        handle_attacks(now)

        # Dodge (T) handling: quick dash + invulnerability
        # note: use the keys state to detect T and left/right for dash direction
        if keys[pygame.K_t]:
            # start dodge if cooldown passed
            if now - last_dodge >= dodge_cooldown:
                last_dodge = now
                inv_end = now + dodge_duration
                invulnerable_until = inv_end
                # determine dash direction
                dash_dir = 0
                if keys[pygame.K_LEFT]:
                    dash_dir = -1
                elif keys[pygame.K_RIGHT]:
                    dash_dir = 1
                else:
                    # default to facing right
                    dash_dir = 1
                try:
                    player.x += dash_dir * dodge_distance
                except Exception:
                    pass

        # update webs
        for w in webs[:]:
            w['rect'].x += w['dir'] * w['speed']
            # check hits
            for rob in robbers[:]:
                if w['rect'].colliderect(rob['rect']):
                    try:
                        robbers.remove(rob)
                    except ValueError:
                        pass
                    try:
                        webs.remove(w)
                    except ValueError:
                        pass
                    score += 1
                    break
            else:
                # remove web if offscreen
                if w['rect'].right < 0 or w['rect'].left > WIDTH:
                    webs.remove(w)

        # update robber attacks (projectiles)
        for a in robber_attacks[:]:
            # update horizontal and vertical components if present
            a['rect'].x += int(a['dir'] * a['speed'])
            a['rect'].y += int(a.get('vy', 0))
            # check hit player
            if a['rect'].colliderect(player):
                # respect dodge invulnerability window as well as hit cooldown
                if now >= invulnerable_until and now - last_hit >= invuln_cooldown:
                    last_hit = now
                    lives -= 1
                try:
                    robber_attacks.remove(a)
                except ValueError:
                    pass
                continue
            # remove if offscreen
            if a['rect'].right < 0 or a['rect'].left > WIDTH or a['rect'].top > HEIGHT + 60:
                try:
                    robber_attacks.remove(a)
                except ValueError:
                    pass

        # Draw everything
        screen.fill(BG)
        draw_buildings()

        # draw rooftop robbers (on top of buildings)
        for r in rooftop_robbers:
            pygame.draw.rect(screen, ROBBER_COLOR, r['rect'])
            pygame.draw.circle(screen, (180,180,180), (r['rect'].centerx, r['rect'].y + 8), 5)

        # draw robbers
        for rob in robbers:
            pygame.draw.rect(screen, ROBBER_COLOR, rob['rect'])
            # simple face
            pygame.draw.circle(screen, (180,180,180), (rob['rect'].centerx, rob['rect'].y + 8), 5)

        # draw webs
        for w in webs:
            pygame.draw.rect(screen, WEB_COLOR, w['rect'])
            # line to player to show web string
            pygame.draw.line(screen, (180,180,255), (w['rect'].centerx, w['rect'].centery), (player.centerx, player.centery), 1)

        draw_player()

        # UI
        txt = font.render(f'Score: {score}', True, UI_COLOR)
        screen.blit(txt, (10, 10))
        life_text = font.render(f'Lives: {lives}', True, UI_COLOR)
        screen.blit(life_text, (WIDTH - life_text.get_width() - 10, 10))
        instr = font.render('S/D punch | W/E kick | V/B web | Arrows move', True, UI_COLOR)
        screen.blit(instr, (10, 40))

        # draw robber attacks
        for a in robber_attacks:
            pygame.draw.rect(screen, (200, 80, 80), a['rect'])

        # update and draw boss attacks
        for ba in boss_attacks[:]:
            ba['rect'].x += int(ba['dir'] * ba['speed'])
            # hit player
            if ba['rect'].colliderect(player):
                # respect dodge invulnerability window as well as hit cooldown
                if now >= invulnerable_until and now - last_hit >= invuln_cooldown:
                    last_hit = now
                    # Venom-origin attacks do heavier damage
                    if ba.get('source') == 'Venom':
                        lives -= 4
                    else:
                        lives -= 2
                try:
                    boss_attacks.remove(ba)
                except ValueError:
                    pass
                continue
            # draw (different color for Venom attacks)
            if ba.get('is_web'):
                # draw like a web and show a line to the player
                pygame.draw.rect(screen, WEB_COLOR, ba['rect'])
                pygame.draw.line(screen, (180,180,255), (ba['rect'].centerx, ba['rect'].centery), (player.centerx, player.centery), 1)
            elif ba.get('source') == 'Venom':
                pygame.draw.rect(screen, (40, 200, 40), ba['rect'])
            else:
                pygame.draw.rect(screen, (220, 120, 40), ba['rect'])
            if ba['rect'].right < 0 or ba['rect'].left > WIDTH:
                try:
                    boss_attacks.remove(ba)
                except ValueError:
                    pass

        # draw bosses (big enemies) and their HP bars
        for boss in bosses:
            btype = boss.get('type', 'Normal')
            if btype in ('Venom', 'Winged-Venom'):
                # draw Venom variants as dark figures
                pygame.draw.rect(screen, (10, 10, 10), boss['rect'])
                # arms
                aw = 12
                ah = int(boss['rect'].h * 0.45)
                left_arm = pygame.Rect(boss['rect'].x - aw, boss['rect'].y + 12, aw, ah)
                right_arm = pygame.Rect(boss['rect'].right, boss['rect'].y + 12, aw, ah)
                pygame.draw.rect(screen, (10, 10, 10), left_arm)
                pygame.draw.rect(screen, (10, 10, 10), right_arm)
                # legs
                lw = 16
                lh = int(boss['rect'].h * 0.5)
                left_leg = pygame.Rect(boss['rect'].x + 10, boss['rect'].bottom - lh, lw, lh)
                right_leg = pygame.Rect(boss['rect'].right - 10 - lw, boss['rect'].bottom - lh, lw, lh)
                pygame.draw.rect(screen, (10, 10, 10), left_leg)
                pygame.draw.rect(screen, (10, 10, 10), right_leg)
                # white eyes (big)
                pygame.draw.circle(screen, (255,255,255), (boss['rect'].centerx - 18, boss['rect'].y + 18), 10)
                pygame.draw.circle(screen, (255,255,255), (boss['rect'].centerx + 18, boss['rect'].y + 18), 10)
                # chest mark
                cx = boss['rect'].centerx
                cy = boss['rect'].y + int(boss['rect'].h * 0.5)
                pygame.draw.polygon(screen, (255,255,255), [(cx-8, cy-2), (cx, cy+12), (cx+8, cy-2)])
                # wings for Winged-Venom
                if btype == 'Winged-Venom':
                    wing_h = 30
                    left_wing = [(boss['rect'].x + 10, boss['rect'].y + 10), (boss['rect'].x - 40, boss['rect'].y - wing_h), (boss['rect'].x + 10, boss['rect'].y + boss['rect'].h//2)]
                    right_wing = [(boss['rect'].right - 10, boss['rect'].y + 10), (boss['rect'].right + 40, boss['rect'].y - wing_h), (boss['rect'].right - 10, boss['rect'].y + boss['rect'].h//2)]
                    pygame.draw.polygon(screen, (30, 30, 30), left_wing)
                    pygame.draw.polygon(screen, (30, 30, 30), right_wing)
            elif btype == 'Kraven':
                # human hunter: more human facial features and clothing
                pygame.draw.rect(screen, (110, 80, 50), boss['rect'])
                # face (human skin tone) near the top
                face_w = boss['rect'].w // 3
                face_h = boss['rect'].h // 3
                face_x = boss['rect'].centerx - face_w//2
                face_y = boss['rect'].y + 8
                pygame.draw.ellipse(screen, (235, 200, 170), (face_x, face_y, face_w, face_h))
                # simple eyes on face
                pygame.draw.circle(screen, (40,40,40), (face_x + face_w//3, face_y + face_h//2), 4)
                pygame.draw.circle(screen, (40,40,40), (face_x + 2*face_w//3, face_y + face_h//2), 4)
                # a hunter vest detail
                pygame.draw.rect(screen, (140, 100, 40), (boss['rect'].x + 10, boss['rect'].y + face_h + 12, boss['rect'].w - 20, boss['rect'].h - face_h - 20))
            elif btype == 'Sandman':
                # sandy, blocky shape
                pygame.draw.rect(screen, (194, 178, 128), boss['rect'])
                # sand pile effect
                for i in range(3):
                    pygame.draw.circle(screen, (210, 190, 140), (boss['rect'].x + 20 + i*30, boss['rect'].bottom - 6), 12)
            elif btype == 'Scorpion':
                pygame.draw.rect(screen, (120, 90, 20), boss['rect'])
                # scorpion tail
                tail_x = boss['rect'].centerx
                tail_y = boss['rect'].y - 6
                pygame.draw.line(screen, (80, 50, 10), (tail_x, boss['rect'].y), (tail_x, boss['rect'].y - 30), 6)
                pygame.draw.circle(screen, (80,50,10), (tail_x, boss['rect'].y - 36), 6)
            elif btype == 'Lizard':
                pygame.draw.rect(screen, (40, 160, 40), boss['rect'])
                # reptile eyes
                pygame.draw.ellipse(screen, (255,255,255), (boss['rect'].centerx - 28, boss['rect'].y + 8, 12, 8))
                pygame.draw.ellipse(screen, (255,255,255), (boss['rect'].centerx + 16, boss['rect'].y + 8, 12, 8))
            else:
                pygame.draw.rect(screen, (100, 30, 30), boss['rect'])
                # eyes for normal boss
                pygame.draw.circle(screen, (255,255,255), (boss['rect'].centerx - 18, boss['rect'].y + 12), 6)
                pygame.draw.circle(screen, (255,255,255), (boss['rect'].centerx + 18, boss['rect'].y + 12), 6)
            # HP bar above
            bar_w = boss['rect'].w - 10
            bar_x = boss['rect'].x + 5
            bar_y = boss['rect'].y - 8
            max_hp = boss.get('max_hp', 14)
            hp_ratio = max(0, boss['hp']) / float(max_hp)
            pygame.draw.rect(screen, (80,80,80), (bar_x, bar_y, bar_w, 6))
            pygame.draw.rect(screen, (200,60,60), (bar_x, bar_y, int(bar_w * hp_ratio), 6))

        pygame.display.flip()

        # check for game over
        if lives <= 0:
            # show game over briefly then return to menu
            go = bigfont.render('GAME OVER', True, (220, 30, 30))
            screen.blit(go, (WIDTH//2 - go.get_width()//2, HEIGHT//2 - go.get_height()//2))
            pygame.display.flip()
            pygame.time.delay(1400)
            return


def main_menu():
    global selected_suit
    while True:
        screen.fill(BG)
        title = bigfont.render('Spider-Man', True, UI_COLOR)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
        instr = font.render('Press ENTER to start, ESC to quit', True, UI_COLOR)
        screen.blit(instr, (WIDTH//2 - instr.get_width()//2, 200))

        # Suit selection instructions
        sel_instr = font.render('Use LEFT/RIGHT to pick a suit, ENTER or A to play', True, UI_COLOR)
        screen.blit(sel_instr, (WIDTH//2 - sel_instr.get_width()//2, 200 + instr.get_height() + 6))

        # show currently selected suit name and a preview
        try:
            sname = suits[selected_suit]['name']
            scol = suits[selected_suit]['color']
        except Exception:
            sname = 'Classic'
            scol = SPIDEY
        info = font.render(f'Selected: {sname}', True, UI_COLOR)
        screen.blit(info, (WIDTH//2 - info.get_width()//2, 260))
        # draw a preview rectangle for the suit
        preview_rect = pygame.Rect(WIDTH//2 - 24, 300, 48, 72)
        pygame.draw.rect(screen, scol, preview_rect)
        pygame.draw.rect(screen, (200,200,200), preview_rect, 2)
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN:
                    print(f"[DEBUG] main_menu: ENTER pressed, starting game with suit index {selected_suit}")
                    return
                if event.key == pygame.K_a:
                    # allow 'A' to also choose/start with the current suit
                    print(f"[DEBUG] main_menu: A pressed, starting game with suit index {selected_suit}")
                    return
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()
                if event.key == pygame.K_LEFT:
                    # change selected suit
                    selected_suit = (selected_suit - 1) % len(suits)
                if event.key == pygame.K_RIGHT:
                    selected_suit = (selected_suit + 1) % len(suits)


if __name__ == '__main__':
    while True:
        main_menu()
        # clear any residual events (e.g. the ENTER key still being down) and give a short pause
        try:
            pygame.event.clear()
            pygame.time.wait(180)
        except Exception:
            pass
        print(f"[DEBUG] Returned from main_menu, selected_suit={selected_suit}")
        # reset values
        robbers.clear()
        webs.clear()
        player.x = WIDTH//2 - 16
        player.y = HEIGHT - 120
        score = 0
        lives = 1000
        last_hit = 0
        robber_attacks.clear()
        # create a large number of rooftop robbers as requested (distributed across buildings)
        rooftop_robbers.clear()
        if len(buildings) > 0:
            now_pop = pygame.time.get_ticks()
            for i in range(900):
                bidx = random.randrange(len(buildings))
                b = buildings[bidx]
                # place them across the roof; make them slightly smaller so many can fit
                rx = b['x'] + random.randint(4, max(4, b['w'] - 24))
                ry = b['y'] - 20
                rrect = pygame.Rect(rx, ry, 18, 18)
                rooftop_robbers.append({'rect': rrect, 'dir': random.choice([-1, 1]), 'speed': random.uniform(0.4, 1.4), 'building_idx': bidx, 'next_attack': now_pop + random.randint(200, 3000)})
        print("[DEBUG] Starting game_loop")
        game_loop()
