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
import math

# Salmon Run: a simple Pygame game for learning
# - You are a salmon swimming upstream (toward the top of the screen).
# - Press SPACE to swim (a short upward burst), LEFT/RIGHT to move, L to jump.
# - Energy is used to swim; rest spots and time restore energy.
# This file is commented in simple terms so a young learner can follow.

pygame.init()
WIDTH, HEIGHT = 640, 480
CELL = 32
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Salmon Run')
clock = pygame.time.Clock()

# Colors
WATER = (20, 100, 150)
SALMON_COLOR = (255, 120, 120)
OBST_COLOR = (90, 50, 20)   # rocks / logs
REST_COLOR = (200, 255, 180)  # calm pool / resting log
UI_COLOR = (255, 255, 255)

# ------------------------------------------------------------------
# Game objects and settings
# ------------------------------------------------------------------

# Player (salmon)
start_x = WIDTH // 2
start_y = HEIGHT - 80
salmon = pygame.Rect(start_x, start_y, CELL, CELL//2)
vel_y = 0
vel_x = 0
swim_power = -10  # upward thrust from SPACE
jump_power = -20  # leap when pressing L (bigger upward)
gravity = 0.12
move_speed = 5
on_jump = False
jump_timer = 0

# Continuous upstream movement (player moves up; obstacles are static world objects)
upstream_speed = 20  # pixels per second (tunable) -- how fast the river moves you upstream

# Tweak swim/jump to smaller values so upstream_speed and swim combine correctly
swim_power = -3   # smaller per-frame upward thrust
jump_power = -8  # smaller jump thrust

# Energy
energy = 100
max_energy = 100
# Energy passive/regen settings
# energy will slowly regenerate over time (units per second)
energy_depletion = 0.0  # previously used passive drain (now 0)
energy_regen = 6.0
swim_energy_cost = 2     # cost per SPACE press

# Obstacles are things in the river like rocks or logs. They don't move vertically
# because the player swims upward to meet them.

# Obstacles (spawn from top, move down)
obstacles = []  # each is dict {rect, speed}
obst_spawn_timer = 0
obst_spawn_interval = 1000  # milliseconds
obst_speed_min = 1.5
obst_speed_max = 3.0

# Resting spots
rests = []  # each is rect
rest_spawn_timer = 0
rest_spawn_interval = 4000  # milliseconds

# visual flow lines
flow_lines = []
flow_line_count = 12

# River-side scenery and NPC fish
trees = []  # list of {'x':..., 'y':..., 'h':..., 'side': 'left'|'right'}
npc_fish = []  # list of {'rect':Rect, 'amp':float, 'period':float, 'phase':float, 'color':(r,g,b)}
npc_spawn_timer = 0
npc_spawn_interval = 1800  # milliseconds

# Fishermen (NPCs on the banks that drop nets)
fishermen = []  # each is dict {'x','y','side','net_timer','net_duration'}
fisher_count = 3
fisher_net_interval_min = 2500
fisher_net_interval_max = 6000
fisher_net_duration = 1200  # how long the net stays active (ms)

# A school of animated fish (sprite animation created in code)
school = []  # list of fish dicts with frames and state
school_count = 70
fish_frame_count = 3
fish_frame_interval = 150  # ms between animation frames

# Net / capture state
caught = False  # whether the player is currently caught in a net
escape_presses = 0  # how many times the player pressed L to escape
escape_needed = 12  # how many L presses are needed to escape
caught_by = None  # which fisherman caught the player (None if not caught)

# Score and distance tracking
highest_upstream = 0  # how high (smaller y) the salmon has reached
score = 0
jump_score = 5  # points per successful jump over obstacle

font = pygame.font.SysFont(None, 28)
large_font = pygame.font.SysFont(None, 48)

# Helper draw functions

def draw_salmon(r):
    # draw the salmon pointing up: make the body a bit taller so it looks like
    # it's swimming toward the top of the screen. We use an ellipse for the body
    # and a small triangle for the tail.
    body_rect = pygame.Rect(r.x, r.y - r.height//2, r.width, r.height * 2)
    pygame.draw.ellipse(screen, SALMON_COLOR, body_rect)
    # tail (pointing downward) - this is the fin behind the fish
    tx = body_rect.centerx
    ty = body_rect.bottom
    pygame.draw.polygon(screen, (200,100,100), [(tx, ty), (tx-10, ty+12), (tx+10, ty+12)])
    # eye (near top) - small black dot to show the fish's face
    pygame.draw.circle(screen, (0,0,0), (body_rect.centerx, body_rect.y + 6), 3)


def draw_obstacle(o):
    r = o['rect']
    pygame.draw.rect(screen, OBST_COLOR, r)
    # small rock detail
    pygame.draw.circle(screen, (120,80,40), (r.x + r.width//2, r.y + r.height//2), min(6, r.width//4))


def draw_rest(r):
    pygame.draw.rect(screen, REST_COLOR, r)
    pygame.draw.rect(screen, (120,160,100), r, 2)


def world_to_screen(r):
    """
    Convert a rectangle in world coordinates to screen coordinates.
    World coordinates are where obstacles/npcs live (they don't move).
    The player's salmon moves, so we shift world y by the salmon's y
    so things appear to scroll as the salmon swims upstream.
    """
    return pygame.Rect(r.x, int(r.y - salmon.y + start_y), r.width, r.height)


def reset_game():
    global salmon, vel_y, vel_x, on_jump, jump_timer, energy, obstacles, rests, highest_upstream, score
    salmon.x = start_x
    salmon.y = start_y
    vel_y = 0
    vel_x = 0
    on_jump = False
    jump_timer = 0
    energy = max_energy
    obstacles = []
    rests = []
    highest_upstream = 0
    score = 0
    # initialize flow lines used for water movement effect
    global flow_lines
    flow_lines = []
    for _ in range(flow_line_count):
        fx = random.randint(0, WIDTH)
        flen = random.randint(40, 140)
        fy = random.randint(0, HEIGHT)
        fs = random.uniform(60, 160)
        flow_lines.append({'x': fx, 'y': fy, 'len': flen, 'speed': fs})
    # initialize trees along the river sides
    global trees, npc_fish, npc_spawn_timer
    trees = []
    for x in range(20, WIDTH, 120):
        # left side tree
        trees.append({'x': 10, 'y': random.randint(HEIGHT//2, HEIGHT-40), 'h': random.randint(40, 90), 'side': 'left'})
        # right side tree
        trees.append({'x': WIDTH-30, 'y': random.randint(HEIGHT//2, HEIGHT-40), 'h': random.randint(40, 90), 'side': 'right'})

    # npc fish list
    npc_fish = []
    npc_spawn_timer = pygame.time.get_ticks() + random.randint(500, 2000)
    # create a few fishermen at different upstream positions
    global fishermen
    fishermen = []
    for i in range(fisher_count):
        side = 'left' if i % 2 == 0 else 'right'
        wx = 20 if side == 'left' else WIDTH - 60
        wy = random.randint(-800, -120)
        fishermen.append({'x': wx, 'y': wy, 'side': side, 'net_timer': pygame.time.get_ticks() + random.randint(1000, 4000), 'net_active_until': 0})
    # create a school of animated fish (many fish that swim upstream)
    global school
    school = []
    for i in range(school_count):
        fw = random.randint(18, 28)
        fx = random.randint(20, WIDTH - 40 - fw)
        fy = random.randint(-2000, start_y)
        fcolor = (random.randint(80, 255), random.randint(60, 220), random.randint(60, 220))
        frames = make_fish_frames(fcolor, fw, fw // 2)
        speed = random.uniform(30, 80)
        school.append({'rect': pygame.Rect(fx, fy, fw, fw // 2), 'frames': frames, 'frame_idx': random.randint(0, fish_frame_count-1), 'frame_timer': random.randint(0, fish_frame_interval), 'frame_interval': fish_frame_interval, 'speed': speed})
    # At reset we also want the player to start fully energized and in the
    # same place. That makes restarting easy to understand when you play.
    # reset caught/net state
    global caught, escape_presses
    caught = False
    escape_presses = 0


def main_menu():
    # show a simple menu until the player presses ENTER
    while True:
        screen.fill(WATER)
        title = large_font.render('Salmon Run', True, UI_COLOR)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//3))
        instr = font.render('SPACE (tap) to swim upstream | LEFT/RIGHT to move | L to jump', True, UI_COLOR)
        screen.blit(instr, (WIDTH//2 - instr.get_width()//2, HEIGHT//2))
        start = font.render('Press ENTER to start', True, UI_COLOR)
        screen.blit(start, (WIDTH//2 - start.get_width()//2, HEIGHT//2 + 40))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            # when the kid presses ENTER we start the game
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                return


def spawn_obstacle():
    # create a rock/log of random width
    w = random.randint(40, 100)
    x = random.randint(0, WIDTH - w)
    # place it somewhere upstream (negative y means above the screen)
    wy = random.randint(-600, -40)
    r = pygame.Rect(x, wy, w, random.randint(20, 40))
    # we keep a speed value but obstacles stay in world space (player moves)
    speed = random.uniform(obst_speed_min, obst_speed_max)
    obstacles.append({'rect': r, 'speed': speed})


def spawn_rest():
    # create a calm pool or log where the salmon can rest and regain energy
    w = random.randint(60, 120)
    x = random.randint(0, WIDTH - w)
    y = random.randint(60, HEIGHT - 200)  # place somewhere mid river
    r = pygame.Rect(x, y, w, 18)
    # keep at most 4 resting places at a time
    if len(rests) < 4:
        rests.append(r)


def spawn_npc_fish():
    # create another fish (NPC) that swims in the river. The fish will bob
    # left and right using a sine wave so it looks alive.
    w = random.randint(20, 36)
    x = random.randint(40, WIDTH-40 - w)
    wy = random.randint(-600, -40)
    r = pygame.Rect(x, wy, w, w//2)
    amp = random.uniform(8, 26)  # how wide the fish swings left-right
    period = random.uniform(1200, 3000)  # how fast it swings (ms)
    phase = random.uniform(0, 2 * 3.14159)  # starting offset so fish differ
    color = (random.randint(100,220), random.randint(80,200), random.randint(80,220))
    npc_fish.append({'rect': r, 'amp': amp, 'period': period, 'phase': phase, 'color': color})


def make_fish_frames(color, w, h):
    """
    Create a few simple frames for a fish sprite using drawing code.
    We return a list of pygame.Surface objects which will be blitted as frames.
    """
    frames = []
    for i in range(fish_frame_count):
        surf = pygame.Surface((w, h), pygame.SRCALPHA)
        surf.fill((0, 0, 0, 0))
        # body
        pygame.draw.ellipse(surf, color, (0, 0, w, h))
        # tail - small triangle that moves a little between frames
        tail_off = -4 + i * 4
        tail_col = (max(0, color[0]-30), max(0, color[1]-30), max(0, color[2]-30))
        # draw tail on the left side so fish looks like moving up
        tx = 0 + tail_off
        ty = h // 2
        pygame.draw.polygon(surf, tail_col, [(tx, ty), (tx-6, ty-6), (tx-6, ty+6)])
        frames.append(surf)
    return frames


def game_loop():
    # game_loop is the main loop that runs while you are playing. It:
    # 1) handles keyboard input (swim, move, jump)
    # 2) updates timers and spawns (obstacles, rests, NPC fish)
    # 3) updates positions (player, NPCs)
    # 4) checks collisions and scoring
    # 5) draws everything on the screen
    global vel_y, vel_x, on_jump, jump_timer, energy, obst_spawn_timer, rest_spawn_timer, highest_upstream, score, npc_spawn_timer, caught, escape_presses, caught_by
    reset_game()
    running = True
    obst_spawn_timer = pygame.time.get_ticks() + random.randint(600, 1400)
    rest_spawn_timer = pygame.time.get_ticks() + random.randint(2000, 5000)

    while running:
        dt = clock.tick(60)
        now = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                # If the player is caught in a net, only allow pressing L to escape
                if caught:
                    if event.key == pygame.K_l:
                        escape_presses += 1
                        # when enough presses are made, escape
                        if escape_presses >= escape_needed:
                            caught = False
                            escape_presses = 0
                            # deactivate the fisherman's net that caught us
                            if caught_by is not None:
                                caught_by['net_active_until'] = 0
                                caught_by = None
                else:
                    # normal controls when not caught
                    if event.key == pygame.K_SPACE and energy >= swim_energy_cost:
                        # swim upstream (tap)
                        vel_y = swim_power
                        energy -= swim_energy_cost
                    if event.key == pygame.K_l and not on_jump and energy >= 5:
                        on_jump = True
                        jump_timer = 18  # frames of being 'leaping'
                        vel_y = jump_power
                        energy -= 5
                    if event.key == pygame.K_LEFT:
                        vel_x = -move_speed
                    if event.key == pygame.K_RIGHT:
                        vel_x = move_speed
            if event.type == pygame.KEYUP:
                if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    vel_x = 0

        # Energy regeneration over time (per second)
        # Swimming and jumping still deduct energy immediately when triggered
        energy = min(max_energy, energy + energy_regen * (dt/1000.0))

        # Spawn obstacles periodically
        if now >= obst_spawn_timer:
            spawn_obstacle()
            obst_spawn_timer = now + random.randint(600, 1600)

        # Spawn rests periodically
        if now >= rest_spawn_timer:
            spawn_rest()
            rest_spawn_timer = now + random.randint(4000, 8000)

        # Obstacles are static in world coordinates now; the salmon moves upward
        # to encounter them. Remove obstacles that are far below the visible area
        # relative to the current salmon position to keep the list tidy.
        for o in obstacles[:]:
            # if obstacle is well below the player's current position (passed), remove
            if o['rect'].top > salmon.y + HEIGHT + 200:
                obstacles.remove(o)

        # Update rests: they are static

        # Apply gravity and movement to salmon (only when not caught)
        if not caught:
            vel_y += gravity * (dt / 16)
            salmon.x += vel_x
            salmon.y += vel_y * (dt / 16)

            # Continuous upstream movement: the salmon is carried upstream
            # (smaller y). This makes the salmon move up continuously instead
            # of moving obstacles downward.
            salmon.y -= upstream_speed * (dt / 1000.0)

        # NPC fish spawn/update
        if now >= npc_spawn_timer:
            spawn_npc_fish()
            npc_spawn_timer = now + random.randint(1200, 3000)

        # Update NPC fish (remove those far below the player's view)
        for nf in npc_fish[:]:
            if nf['rect'].top > salmon.y + HEIGHT + 200:
                npc_fish.remove(nf)

        # Fishermen net timing: activate nets periodically
        for f in fishermen:
            if now >= f['net_timer'] and f.get('net_active_until', 0) <= now:
                # start a net drop
                f['net_active_until'] = now + fisher_net_duration
                f['net_timer'] = now + random.randint(fisher_net_interval_min, fisher_net_interval_max)

        # Update animated school: move upstream and advance animation frames
        for sf in school[:]:
            # move upstream (smaller y in world coordinates)
            sf['rect'].y -= sf['speed'] * (dt / 1000.0)
            # advance frame timer
            sf['frame_timer'] += dt
            if sf['frame_timer'] >= sf['frame_interval']:
                sf['frame_idx'] = (sf['frame_idx'] + 1) % len(sf['frames'])
                sf['frame_timer'] -= sf['frame_interval']
            # if fish swims too far upstream above the player, wrap it downstream
            if sf['rect'].bottom < salmon.y - 800:
                sf['rect'].y += 2200

        # Clamp to screen
        salmon.x = max(0, min(WIDTH - salmon.width, salmon.x))
        salmon.y = max(0, min(HEIGHT - salmon.height, salmon.y))

        # Jump timer
        if on_jump:
            jump_timer -= 1
            if jump_timer <= 0:
                on_jump = False

        # Collision detection with world objects. Convert each world rect to
        # screen rect before checking collision with the player's salmon.
        salmon_rect = salmon
        hit = False
        for o in obstacles[:]:
            o_screen = world_to_screen(o['rect'])
            if salmon_rect.colliderect(o_screen):
                # if jumping while overlapping, count as successful jump
                if on_jump:
                    score += jump_score
                    obstacles.remove(o)
                else:
                    hit = True
                    break
        if hit:
            # Game over -> back to main menu
            over = large_font.render('You were eaten! Returning to menu...', True, (255, 50, 50))
            screen.blit(over, (WIDTH//2 - over.get_width()//2, HEIGHT//2))
            pygame.display.flip()
            pygame.time.wait(1200)
            return

        # Resting: regain energy on contact (convert rest to screen coords first)
        for r in rests[:]:
            r_screen = world_to_screen(r)
            if salmon_rect.colliderect(r_screen):
                energy = min(max_energy, energy + 20)
                # remove rest place after used
                rests.remove(r)

        # Scoring: how far upstream (smaller y) the salmon got
        upstream_distance = max(0, start_y - salmon.y)
        if upstream_distance > highest_upstream:
            highest_upstream = upstream_distance
            score = int(highest_upstream // 5)  # 1 point per 5 pixels (tunable)

        # Draw
        screen.fill(WATER)

        # draw trees on both river sides
        for t in trees:
            if t['side'] == 'left':
                trunk_x = t['x']
            else:
                trunk_x = t['x']
            trunk_y = t['y']
            trunk_w = 8
            trunk_h = int(t['h'] * 0.5)
            pygame.draw.rect(screen, (80, 50, 20), (trunk_x, trunk_y, trunk_w, trunk_h))
            # foliage triangle
            if t['side'] == 'left':
                fx = trunk_x + trunk_w//2
                pygame.draw.polygon(screen, (20,120,40), [(fx, trunk_y - t['h']), (fx - 18, trunk_y), (fx + 18, trunk_y)])
            else:
                fx = trunk_x + trunk_w//2
                pygame.draw.polygon(screen, (20,120,40), [(fx, trunk_y - t['h']), (fx - 18, trunk_y), (fx + 18, trunk_y)])

        # draw subtle flow lines to simulate water movement
        for fl in flow_lines:
            # update position
            fl['y'] += fl['speed'] * (dt / 1000.0)
            if fl['y'] - fl['len'] > HEIGHT:
                fl['y'] = -fl['len']
                fl['x'] = random.randint(0, WIDTH)
            # draw as a thin pale line
            pygame.draw.line(screen, (230, 240, 255), (fl['x'], fl['y']), (fl['x'], fl['y'] + fl['len']), 2)

        # draw rests (convert to screen space first)
        for r in rests:
            r_screen = world_to_screen(r)
            draw_rest(r_screen)

        # draw the animated school of fish (many small sprites that swim upstream)
        for sf in school:
            frame = sf['frames'][sf['frame_idx']]
            s_pos = world_to_screen(sf['rect'])
            # blit the sprite frame at the calculated screen position
            screen.blit(frame, (s_pos.x, s_pos.y))

        # draw NPC fish (they oscillate horizontally for a swimming effect)
        for nf in npc_fish:
            t = now
            offset = int(nf['amp'] * math.sin((t + nf['phase']) * (2 * 3.14159 / nf['period'])))
            draw_x = nf['rect'].x + offset
            draw_y = nf['rect'].y - salmon.y + start_y
            pygame.draw.ellipse(screen, nf['color'], (draw_x, draw_y, nf['rect'].width, nf['rect'].height))

        # draw obstacles (convert to screen space first)
        for o in obstacles:
            o_screen = world_to_screen(o['rect'])
            draw_obstacle({'rect': o_screen})

        # draw fishermen and their nets (they live in world coords)
        for f in fishermen:
            f_screen_y = int(f['y'] - salmon.y + start_y)
            # draw a small boat or person on the bank
            bx = f['x']
            by = f_screen_y - 6
            pygame.draw.rect(screen, (100, 60, 20), (bx, by, 28, 8))
            # if net is active, draw a small net near the fisherman
            if f.get('net_active_until', 0) > now:
                net_h = 12
                net_w = 40  # small net
                # place the net near the fisher side
                if f['side'] == 'left':
                    net_x = f['x'] + 30
                else:
                    net_x = f['x'] - net_w - 10
                net_y = f_screen_y
                pygame.draw.rect(screen, (200,200,200), (net_x, net_y, net_w, net_h))
                # if the net touches the player and not already caught, start caught state
                net_rect = pygame.Rect(net_x, net_y, net_w, net_h)
                if salmon.colliderect(net_rect) and not caught:
                    caught = True
                    escape_presses = 0
                    caught_by = f

        draw_salmon(salmon)

    # UI
        energy_bar_w = 200
        energy_pct = energy / max_energy
        pygame.draw.rect(screen, (0,0,0), (10, 10, energy_bar_w+4, 18), 1)
        pygame.draw.rect(screen, (50,200,250), (12, 12, int((energy_bar_w-4) * energy_pct), 12))
        txt = font.render(f'Energy: {int(energy)}', True, UI_COLOR)
        screen.blit(txt, (10, 32))

        score_txt = font.render(f'Score: {score}', True, UI_COLOR)
        screen.blit(score_txt, (WIDTH - 120, 10))

        instr = font.render('SPACE to swim (tap fast) | L to leap | Left/Right to move', True, UI_COLOR)
        screen.blit(instr, (WIDTH//2 - instr.get_width()//2, HEIGHT - 30))

        # If the player is caught in a net, show escape progress
        if caught:
            msg = font.render(f'Caught! Press L to escape: {escape_presses}/{escape_needed}', True, (255, 220, 20))
            screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 + 30))

        pygame.display.flip()


if __name__ == '__main__':
    while True:
        main_menu()
        game_loop()
 