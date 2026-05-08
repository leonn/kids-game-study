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

pygame.init()
WIDTH, HEIGHT = 640, 400
CELL = 32
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('TITAN FIGHTERS')
clock = pygame.time.Clock()

# Titan definitions: name, color, attack key, pixel art, attack effect
TITANS = [
    {"name": "Pyros", "color": (255, 80, 40), "attack_key": pygame.K_a},
    {"name": "Glacius", "color": (80, 180, 255), "attack_key": pygame.K_s},
    {"name": "Terra", "color": (120, 200, 80), "attack_key": pygame.K_d},
    {"name": "Volt", "color": (255, 255, 80), "attack_key": pygame.K_f},
    {"name": "Shadow", "color": (80, 80, 80), "attack_key": pygame.K_g},
    {"name": "Aero", "color": (180, 220, 255), "attack_key": pygame.K_h},
    {"name": "Venom", "color": (80, 255, 120), "attack_key": pygame.K_j},
    {"name": "Crystal", "color": (180, 255, 255), "attack_key": pygame.K_k},
    {"name": "Solar", "color": (255, 180, 40), "attack_key": pygame.K_l},
    {"name": "Titanus", "color": (200, 200, 200), "attack_key": pygame.K_SEMICOLON},
]

# Titan pixel art and attack effect
# Each titan has a draw function and attack effect

titan_x = 80
titan_y = HEIGHT//2
titan_punches = 0

def draw_titan(idx, x, y, attack=False, punch_left=False, punch_right=False):
    titan = TITANS[idx]
    c = titan["color"]
    # Monster body: big, hunched, claws, horns, glowing eyes
    # Body
    pygame.draw.ellipse(screen, c, (x, y, CELL+16, CELL*2+8))
    # Head (large, hunched)
    pygame.draw.ellipse(screen, c, (x+CELL//4, y-CELL//2, CELL//2+8, CELL//2+8))
    # Eyes (glowing)
    pygame.draw.circle(screen, (255,0,0), (x+CELL//2+8, y-CELL//2+12), 7)
    pygame.draw.circle(screen, (255,255,0), (x+CELL//2-8, y-CELL//2+12), 7)
    # Mouth (scary)
    pygame.draw.arc(screen, (0,0,0), (x+CELL//4, y-CELL//2+24, CELL//2+8, 12), 3.14, 0, 3)
    # Arms (default)
    left_arm = pygame.Rect(x-24, y+CELL//2, 24, 12)
    right_arm = pygame.Rect(x+CELL+16, y+CELL//2, 24, 12)
    pygame.draw.rect(screen, c, left_arm)
    pygame.draw.rect(screen, c, right_arm)
    # Punch animation
    if punch_left:
        pygame.draw.rect(screen, (255,0,0), (x-40, y+CELL//2-8, 24, 16))
    if punch_right:
        pygame.draw.rect(screen, (255,0,0), (x+CELL+32, y+CELL//2-8, 24, 16))
    # Claws
    pygame.draw.polygon(screen, (180,180,180), [(x-12, y+CELL+16), (x-2, y+CELL+8), (x+8, y+CELL+24)])
    pygame.draw.polygon(screen, (180,180,180), [(x+CELL+28, y+CELL+16), (x+CELL+18, y+CELL+8), (x+CELL+8, y+CELL+24)])
    # Legs (thick, clawed)
    pygame.draw.rect(screen, c, (x+CELL//8, y+CELL*2, CELL//2, CELL//2+8))
    pygame.draw.rect(screen, c, (x+CELL//2+8, y+CELL*2, CELL//2, CELL//2+8))
    pygame.draw.polygon(screen, (180,180,180), [(x+CELL//8, y+CELL*2+CELL//2+8), (x+CELL//8+8, y+CELL*2+CELL//2+24), (x+CELL//8+16, y+CELL*2+CELL//2+8)])
    pygame.draw.polygon(screen, (180,180,180), [(x+CELL//2+8, y+CELL*2+CELL//2+8), (x+CELL//2+16, y+CELL*2+CELL//2+24), (x+CELL//2+24, y+CELL*2+CELL//2+8)])
    # Horns
    pygame.draw.polygon(screen, (255,255,255), [(x+CELL//2, y-CELL//2), (x+CELL//2-12, y-CELL//2-24), (x+CELL//2+12, y-CELL//2-24)])
    # Spikes on back
    for i in range(5):
        pygame.draw.polygon(screen, (255,255,255), [(x+CELL//2+i*8, y+8), (x+CELL//2+i*8-4, y-8), (x+CELL//2+i*8+4, y-8)])
    # Aura
    pygame.draw.ellipse(screen, (80,0,80), (x-16, y-16, CELL+48, CELL*2+40), 2)
    # Attack effect
    if attack:
        draw_attack(idx, x, y)

def draw_attack(idx, x, y):
    titan = TITANS[idx]
    c = titan["color"]
    if idx == 0: # Pyros: fireball
        pygame.draw.circle(screen, (255,80,0), (x+CELL+24, y+CELL), 12)
    elif idx == 1: # Glacius: ice shard
        pygame.draw.polygon(screen, (180,255,255), [(x+CELL+24, y+CELL), (x+CELL+32, y+CELL-8), (x+CELL+32, y+CELL+8)])
    elif idx == 2: # Terra: rock
        pygame.draw.rect(screen, (120,80,40), (x+CELL+24, y+CELL, 16, 16))
    elif idx == 3: # Volt: lightning
        pygame.draw.line(screen, (255,255,0), (x+CELL+24, y+CELL), (x+CELL+40, y+CELL+16), 4)
    elif idx == 4: # Shadow: dark blast
        pygame.draw.circle(screen, (40,40,40), (x+CELL+24, y+CELL), 14)
    elif idx == 5: # Aero: wind gust
        pygame.draw.arc(screen, (180,220,255), (x+CELL+16, y+CELL-8, 24, 16), 0, 3.14, 4)
    elif idx == 6: # Venom: poison spit
        pygame.draw.circle(screen, (80,255,120), (x+CELL+24, y+CELL), 10)
    elif idx == 7: # Crystal: crystal spike
        pygame.draw.polygon(screen, (180,255,255), [(x+CELL+24, y+CELL), (x+CELL+32, y+CELL-8), (x+CELL+32, y+CELL+8)])
    elif idx == 8: # Solar: solar flare
        pygame.draw.circle(screen, (255,180,40), (x+CELL+24, y+CELL), 16)
    elif idx == 9: # Titanus: steel punch
        pygame.draw.rect(screen, (120,120,120), (x+CELL+24, y+CELL, 20, 12))

# Game state
current_titan = 0
attack_active = False
attack_timer = 0
score = 0

def main_menu():
    while True:
        screen.fill((0,0,0))
        font = pygame.font.SysFont(None, 64)
        title = font.render('TITAN FIGHTERS', True, (255,255,80))
        screen.blit(title, (WIDTH//2-title.get_width()//2, HEIGHT//3))
        font2 = pygame.font.SysFont(None, 32)
        msg = font2.render('Q/E: Change Titan | Attack: A S D F G H J K L ;', True, (255,255,255))
        screen.blit(msg, (WIDTH//2-msg.get_width()//2, HEIGHT//2))
        msg2 = font2.render('Press SPACE to Start', True, (255,255,255))
        screen.blit(msg2, (WIDTH//2-msg2.get_width()//2, HEIGHT//2+40))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return

def game_loop():
    global current_titan, attack_active, attack_timer, score, titan_x, titan_y, titan_punches
    current_titan = 0
    attack_active = False
    attack_timer = 0
    score = 0
    titan_x = 80
    titan_y = HEIGHT//2
    titan_punches = 0
    punch_left = False
    punch_right = False
    enemy_x = WIDTH-200
    enemy_y = HEIGHT//2-40
    enemy_alive = True
    enemy_punches = 0
    enemy_punch_left = False
    enemy_punch_right = False
    enemy_idx = (current_titan+1)%len(TITANS)
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_q:
                    current_titan = (current_titan-1)%len(TITANS)
                elif event.key == pygame.K_e:
                    current_titan = (current_titan+1)%len(TITANS)
                elif event.key == TITANS[current_titan]["attack_key"]:
                    attack_active = True
                    attack_timer = 10
                elif event.key == pygame.K_c:
                    titan_x -= 16
                elif event.key == pygame.K_v:
                    titan_x += 16
                elif event.key == pygame.K_b:
                    punch_left = True
                    titan_punches += 1
                elif event.key == pygame.K_n:
                    punch_right = True
                    titan_punches += 1
            elif event.type == pygame.KEYUP:
                if event.key == TITANS[current_titan]["attack_key"]:
                    attack_active = False
                elif event.key == pygame.K_b:
                    punch_left = False
                elif event.key == pygame.K_n:
                    punch_right = False
        # Titan dies after 10 punches
        if titan_punches >= 10:
            score += 1
            titan_punches = 0
            current_titan = (current_titan+1)%len(TITANS)
            titan_x = 80
            titan_y = HEIGHT//2
            # Reset enemy
            enemy_x = WIDTH-200
            enemy_y = HEIGHT//2-40
            enemy_alive = True
            enemy_punches = 0
            enemy_idx = (current_titan+1)%len(TITANS)
        # Enemy AI: move left/right, attack randomly, punch randomly
        if enemy_alive:
            enemy_x += random.choice([-2,2])
            enemy_x = max(WIDTH//2+40, min(WIDTH-120, enemy_x))
            if random.random()<0.02:
                enemy_attack = True
            else:
                enemy_attack = False
            # AI punches
            if random.random()<0.03:
                enemy_punch_left = True
                enemy_punches += 1
            else:
                enemy_punch_left = False
            if random.random()<0.03:
                enemy_punch_right = True
                enemy_punches += 1
            else:
                enemy_punch_right = False
        # Enemy dies after 10 punches
        if enemy_punches >= 10:
            score += 1
            enemy_punches = 0
            enemy_alive = False
        # Attack timer
        if attack_active:
            attack_timer -= 1
            if attack_timer<=0:
                attack_active = False
        # Collision: if attack active and enemy in range
        if attack_active and enemy_alive:
            ax = titan_x+CELL+24
            ay = titan_y
            if enemy_x < ax+40 and enemy_x > ax-40 and abs(enemy_y-ay)<40:
                enemy_alive = False
                score += 1
        # Draw
        screen.fill((20,20,40))
        # Player titan
        draw_titan(current_titan, titan_x, titan_y, attack=attack_active, punch_left=punch_left, punch_right=punch_right)
        # Enemy titan
        if enemy_alive:
            draw_titan(enemy_idx, enemy_x, enemy_y, attack=enemy_attack if enemy_alive else False, punch_left=enemy_punch_left, punch_right=enemy_punch_right)
        else:
            font = pygame.font.SysFont(None, 32)
            msg = font.render('Enemy Defeated! Press SPACE for next.', True, (255,255,255))
            screen.blit(msg, (WIDTH//2-msg.get_width()//2, HEIGHT//2+80))
        # UI
        font = pygame.font.SysFont(None, 32)
        name = TITANS[current_titan]["name"]
        ui = font.render(f'Titan: {name} | Score: {score}', True, TITANS[current_titan]["color"])
        screen.blit(ui, (20,20))
        pygame.display.flip()
        clock.tick(30)
        # Next round
        if not enemy_alive:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    enemy_x = WIDTH-200
                    enemy_y = HEIGHT//2-40
                    enemy_alive = True
                    enemy_punches = 0
                    enemy_idx = (current_titan+1)%len(TITANS)
                    break

if __name__ == '__main__':
    while True:
        main_menu()
        game_loop()
