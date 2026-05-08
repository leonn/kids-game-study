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
Sleeping Dragons

Controls:
- Arrow keys: move the hero
- S: sword (attack / put dragon to sleep when close)
- A: shield (blocks one fire projectile while held)

Goal: collect 20 eggs from dragon lairs. There are 50 dragons, each with a different number of eggs.
Dragons sleep and wake with different timers. When awake they are dangerous and may spit fire.
The hero starts with 40 lives. Game ends when the hero collects 20 eggs (win) or loses all lives (lose).

This is a single-file Pygame game and uses simple shapes.
"""

pygame.init()
WIDTH, HEIGHT = 1024, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Sleeping Dragons')
clock = pygame.time.Clock()

# Colors
BG = (30, 40, 50)
HERO_COLOR = (40, 160, 220)
DRAGON_SLEEP = (120, 40, 20)
DRAGON_AWAKE = (200, 80, 40)
EGG_COLOR = (245, 220, 120)
FIRE_COLOR = (255, 100, 20)
SHIELD_COLOR = (200, 200, 240)
UI_COLOR = (230, 230, 230)

# Player
player = pygame.Rect(60, HEIGHT - 80, 28, 40)
player_speed = 4
facing = 1  # 1 = right, -1 = left
sword_cooldown = 350
last_sword = 0
shielding = False

# Game state
eggs_needed = 20
eggs_collected = 0
lives = 40

# Dragons: spawn 50 dragons arranged in a loose grid
dragons = []
dragon_count = 3  # reduced from 50 (user requested to take away 47 dragons)

def place_dragons():
    dragons.clear()
    cols = 10
    rows = 5
    margin_x = 60
    margin_y = 80
    spacing_x = (WIDTH - 2 * margin_x) // (cols - 1)
    spacing_y = (HEIGHT - 200 - margin_y) // (rows - 1)
    for i in range(dragon_count):
        cx = i % cols
        cy = i // cols
        x = margin_x + cx * spacing_x + random.randint(-24, 24)
        y = margin_y + cy * spacing_y + random.randint(-12, 12)
        w, h = 40, 28
        rect = pygame.Rect(x, y, w, h)
        # give each dragon a different egg count (0-3) but make overall at least eggs_needed
        eggs = random.randint(0, 3)
        # sleep/wake durations (ms)
        asleep = random.choice([True, False])
        awake_duration = random.randint(3000, 9000)
        asleep_duration = random.randint(3000, 10000)
        # initial toggle time
        next_toggle = pygame.time.get_ticks() + random.randint(800, 4000)
        # fire cooldown
        fire_cd = random.randint(900, 2500)
        dragons.append({'rect': rect, 'eggs': eggs, 'egg_rects': [], 'awake': not asleep, 'next_toggle': next_toggle,
                        'awake_duration': awake_duration, 'asleep_duration': asleep_duration, 'fire_cd': fire_cd,
                        'last_fire': 0})

    # ensure there are at least eggs_needed eggs total
    total = sum(d['eggs'] for d in dragons)
    idx = 0
    while total < eggs_needed:
        dragons[idx % len(dragons)]['eggs'] += 1
        total += 1
        idx += 1

    # create egg rects for each dragon
    for d in dragons:
        d['egg_rects'].clear()
        for i in range(d['eggs']):
            ex = d['rect'].centerx + random.randint(-18, 18)
            ey = d['rect'].bottom + 8 + i * 6
            er = pygame.Rect(ex, ey, 8, 10)
            d['egg_rects'].append(er)


place_dragons()

# Fire projectiles
fires = []  # each: {'rect','dirx','diry','speed'}

font = pygame.font.SysFont(None, 28)
bigfont = pygame.font.SysFont(None, 56)

def draw():
    screen.fill(BG)
    # draw dragons and eggs
    for d in dragons:
        color = DRAGON_AWAKE if d['awake'] else DRAGON_SLEEP
        pygame.draw.ellipse(screen, color, d['rect'])
        # simple eye when awake
        if d['awake']:
            pygame.draw.circle(screen, (255,255,255), (d['rect'].centerx + 6, d['rect'].y + 6), 3)
        # eggs
        for er in d['egg_rects']:
            pygame.draw.ellipse(screen, EGG_COLOR, er)

    # draw fires
    for f in fires:
        pygame.draw.rect(screen, FIRE_COLOR, f['rect'])

    # draw player
    pygame.draw.rect(screen, HERO_COLOR, player)
    # sword indicator when sword pressed will be drawn in update loop
    # shield overlay
    if shielding:
        pygame.draw.circle(screen, SHIELD_COLOR, (player.centerx, player.centery), 26, 3)

    # UI
    txt = font.render(f'Eggs: {eggs_collected}/{eggs_needed}', True, UI_COLOR)
    screen.blit(txt, (12, 12))
    life_txt = font.render(f'Lives: {lives}', True, UI_COLOR)
    screen.blit(life_txt, (WIDTH - life_txt.get_width() - 12, 12))
    instr = font.render('Arrows move | S = sword | A = shield', True, UI_COLOR)
    screen.blit(instr, (12, HEIGHT - 32))

    pygame.display.flip()


def game_loop():
    global facing, last_sword, shielding, eggs_collected, lives
    running = True
    sword_active = False
    sword_time = 180
    sword_rect = None
    while running:
        dt = clock.tick(60)
        now = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

        keys = pygame.key.get_pressed()
        dx = 0
        dy = 0
        if keys[pygame.K_LEFT]:
            dx = -player_speed
            facing = -1
        if keys[pygame.K_RIGHT]:
            dx = player_speed
            facing = 1
        if keys[pygame.K_UP]:
            dy = -player_speed
        if keys[pygame.K_DOWN]:
            dy = player_speed

        player.x += dx
        player.y += dy
        # keep inside
        player.x = max(0, min(WIDTH - player.width, player.x))
        player.y = max(80, min(HEIGHT - player.height - 8, player.y))

        # shielding
        shielding = keys[pygame.K_a]

        # sword
        if keys[pygame.K_s] and now - last_sword >= sword_cooldown:
            last_sword = now
            sword_active = True
            # create sword hitbox in facing direction
            if facing == 1:
                sword_rect = pygame.Rect(player.right, player.y + 6, 28, 16)
            else:
                sword_rect = pygame.Rect(player.x - 28, player.y + 6, 28, 16)

        if sword_active and now - last_sword >= sword_time:
            sword_active = False
            sword_rect = None

        # dragons toggle awake/asleep
        for d in dragons:
            if now >= d['next_toggle']:
                # toggle
                d['awake'] = not d['awake']
                if d['awake']:
                    d['next_toggle'] = now + d['awake_duration']
                else:
                    d['next_toggle'] = now + d['asleep_duration']

            # if awake, maybe spit fire toward player
            if d['awake']:
                if now - d['last_fire'] >= d['fire_cd']:
                    # spit a fire toward the player
                    d['last_fire'] = now
                    fx = d['rect'].centerx
                    fy = d['rect'].centery
                    frect = pygame.Rect(fx, fy, 8, 8)
                    # direction vector normalized
                    dxp = player.centerx - fx
                    dyp = player.centery - fy
                    dist = max(1, (dxp*dxp + dyp*dyp) ** 0.5)
                    dirx = dxp / dist
                    diry = dyp / dist
                    speed = random.uniform(3.0, 5.0)
                    fires.append({'rect': frect, 'dirx': dirx, 'diry': diry, 'speed': speed, 'owner': d})

            # if sword hits dragon and dragon is awake, put it to sleep (player 'wins' that fight)
            if sword_rect and sword_rect.colliderect(d['rect']) and d['awake']:
                d['awake'] = False
                d['next_toggle'] = now + d['asleep_duration']

        # update fires
        for f in fires[:]:
            f['rect'].x += int(f['dirx'] * f['speed'])
            f['rect'].y += int(f['diry'] * f['speed'])
            # remove if offscreen
            if f['rect'].right < 0 or f['rect'].left > WIDTH or f['rect'].bottom < 0 or f['rect'].top > HEIGHT:
                try:
                    fires.remove(f)
                except ValueError:
                    pass
                continue
            # collision with player
            if f['rect'].colliderect(player):
                try:
                    fires.remove(f)
                except ValueError:
                    pass
                if shielding:
                    # block and do nothing
                    pass
                else:
                    lives -= 1

        # pick up eggs: only if dragon is asleep (or sworded it to sleep just now)
        for d in dragons:
            for er in d['egg_rects'][:]:
                if player.colliderect(er):
                    if not d['awake']:
                        d['egg_rects'].remove(er)
                        eggs_collected += 1
                    else:
                        # if trying to pick eggs while awake, dragon will spit immediately and damage
                        # immediate penalty
                        if not shielding:
                            lives -= 1

        # win/lose
        if eggs_collected >= eggs_needed:
            return 'win'
        if lives <= 0:
            return 'lose'

        # draw
        draw()

        # draw sword if active (overlay)
        if sword_active and sword_rect:
            pygame.draw.rect(screen, (220,220,220), sword_rect)
            pygame.display.flip()


def main():
    global eggs_collected, lives
    while True:
        eggs_collected = 0
        lives = 40
        place_dragons()
        # simple menu
        screen.fill(BG)
        title = bigfont.render('Sleeping Dragons', True, UI_COLOR)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 120))
        info = font.render('Collect 20 eggs from dragon lairs. S=sword A=shield. Press ENTER to start.', True, UI_COLOR)
        screen.blit(info, (WIDTH//2 - info.get_width()//2, 220))
        pygame.display.flip()
        waiting = True
        while waiting:
            for e in pygame.event.get():
                if e.type == pygame.QUIT:
                    pygame.quit(); sys.exit()
                if e.type == pygame.KEYDOWN:
                    if e.key == pygame.K_RETURN:
                        waiting = False
        result = game_loop()
        # show result
        screen.fill(BG)
        if result == 'win':
            msg = bigfont.render('YOU WIN!', True, (120, 240, 120))
        else:
            msg = bigfont.render('GAME OVER', True, (240, 80, 80))
        screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2 - msg.get_height()//2))
        pygame.display.flip()
        pygame.time.wait(1800)

if __name__ == '__main__':
    main()
