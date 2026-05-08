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

# Drive game - choose car, boat, or plane
# Kid-friendly: avoid hitting living things. Each hit deducts points.
# - Car: avoid kids (-3 points)
# - Boat: avoid fish (-2 points)
# - Plane: avoid birds (-1 point)
# Start with 300 points. If points drop to 0 or below you lose and return to menu.

pygame.init()
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Drive - Choose your vehicle')
clock = pygame.time.Clock()

FONT = pygame.font.SysFont(None, 28)
BIG = pygame.font.SysFont(None, 48)

# Game state
points_start = 300

# Timers
spawn_timer = 0
spawn_interval = 1000


def main_menu():
    # Let the player pick car, boat, or plane
    while True:
        screen.fill((30, 120, 180))
        title = BIG.render('Drive: choose Car, Boat or Plane', True, (255, 255, 255))
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 80))

        car_txt = FONT.render('Press C for Car (avoid kids, -3 points)', True, (255, 255, 255))
        boat_txt = FONT.render('Press B for Boat (avoid fish, -2 points)', True, (255, 255, 255))
        plane_txt = FONT.render('Press P for Plane (avoid birds, -1 point)', True, (255, 255, 255))
        instr = FONT.render('Use arrow keys to move. Press ESC to quit.', True, (255, 255, 255))

        screen.blit(car_txt, (WIDTH//2 - car_txt.get_width()//2, 220))
        screen.blit(boat_txt, (WIDTH//2 - boat_txt.get_width()//2, 260))
        screen.blit(plane_txt, (WIDTH//2 - plane_txt.get_width()//2, 300))
        screen.blit(instr, (WIDTH//2 - instr.get_width()//2, 360))

        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_c:
                    return 'car'
                if event.key == pygame.K_b:
                    return 'boat'
                if event.key == pygame.K_p:
                    return 'plane'
                if event.key == pygame.K_ESCAPE:
                    pygame.quit(); sys.exit()


def run_game(vehicle):
    # Reset state
    points = points_start
    player = pygame.Rect(WIDTH//2 - 20, HEIGHT - 100, 40, 40)
    speed = 5
    hazards = []  # list of dict {rect, type, speed}
    global spawn_timer, spawn_interval
    spawn_timer = pygame.time.get_ticks() + 800

    # Appearance based on vehicle
    if vehicle == 'car':
        bg_color = (50, 50, 50)
    elif vehicle == 'boat':
        bg_color = (20, 100, 160)
        player = pygame.Rect(WIDTH//2 - 30, HEIGHT//2, 60, 30)
        speed = 4
    else:  # plane
        bg_color = (100, 180, 240)
        player = pygame.Rect(WIDTH//2 - 20, HEIGHT//3, 40, 40)
        speed = 6

    running = True
    last_time = pygame.time.get_ticks()
    while running:
        dt = clock.tick(60)
        now = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return

        keys = pygame.key.get_pressed()
        # Movement controls: arrow keys
        if keys[pygame.K_LEFT]:
            player.x -= speed
        if keys[pygame.K_RIGHT]:
            player.x += speed
        if keys[pygame.K_UP]:
            player.y -= speed
        if keys[pygame.K_DOWN]:
            player.y += speed

        # Keep player on screen
        player.x = max(0, min(WIDTH - player.width, player.x))
        player.y = max(0, min(HEIGHT - player.height, player.y))

        # Spawn hazards depending on vehicle type
        if now >= spawn_timer:
            spawn_timer = now + spawn_interval
            if vehicle == 'car':
                # kids cross from left or right at random y near bottom
                w, h = 20, 30
                side = random.choice(['left','right'])
                y = random.randint(HEIGHT-160, HEIGHT-60)
                if side == 'left':
                    r = pygame.Rect(-w, y, w, h)
                    s = random.randint(3, 6)
                else:
                    r = pygame.Rect(WIDTH, y, w, h)
                    s = -random.randint(3, 6)
                hazards.append({'rect': r, 'type': 'kid', 'speed': s})
            elif vehicle == 'boat':
                # fish swim across underwater
                w, h = 24, 12
                x = random.randint(20, WIDTH-40)
                r = pygame.Rect(x, HEIGHT + 10, w, h)
                hazards.append({'rect': r, 'type': 'fish', 'speed': -random.uniform(1.0, 2.5)})
            else:
                # birds fly across the sky
                w, h = 28, 20
                side = random.choice(['left','right'])
                y = random.randint(40, HEIGHT//2)
                if side == 'left':
                    r = pygame.Rect(-w, y, w, h)
                    s = random.randint(4, 8)
                else:
                    r = pygame.Rect(WIDTH, y, w, h)
                    s = -random.randint(4, 8)
                hazards.append({'rect': r, 'type': 'bird', 'speed': s})

        # Update hazards positions and check collisions
        for h in hazards[:]:
            h['rect'].x += int(h['speed'])
            h['rect'].y += int(h.get('yspeed', 0))
            # If hazard leaves screen, remove it
            if h['rect'].right < -50 or h['rect'].left > WIDTH + 50 or h['rect'].bottom < -50 or h['rect'].top > HEIGHT + 50:
                hazards.remove(h)
                continue

            # Collision
            if player.colliderect(h['rect']):
                if h['type'] == 'kid':
                    points -= 3
                elif h['type'] == 'fish':
                    points -= 2
                elif h['type'] == 'bird':
                    points -= 1
                # remove hazard after hit
                if h in hazards:
                    hazards.remove(h)

        # Draw
        screen.fill(bg_color)

        # Draw road/water/sky decorations
        if vehicle == 'car':
            # road strip
            pygame.draw.rect(screen, (30,30,30), (0, HEIGHT-140, WIDTH, 140))
        elif vehicle == 'boat':
            # water waves (simple)
            for i in range(0, WIDTH, 40):
                pygame.draw.arc(screen, (255,255,255), (i, HEIGHT-120, 40, 40), 3.14, 6.28, 1)
        else:
            # clouds
            for i in range(5):
                pygame.draw.ellipse(screen, (255,255,255), (i*160 + 20, 30, 80, 30))

        # Draw hazards
        for h in hazards:
            if h['type'] == 'kid':
                pygame.draw.rect(screen, (255,200,180), h['rect'])
                # head
                pygame.draw.circle(screen, (255,220,200), (h['rect'].centerx, h['rect'].y + 6), 6)
            elif h['type'] == 'fish':
                pygame.draw.ellipse(screen, (200,100,50), h['rect'])
            elif h['type'] == 'bird':
                pygame.draw.polygon(screen, (100,100,100), [(h['rect'].x, h['rect'].y+h['rect'].height//2), (h['rect'].x+h['rect'].width//2, h['rect'].y), (h['rect'].x+h['rect'].width, h['rect'].y+h['rect'].height//2)])

        # Draw player vehicle
        if vehicle == 'car':
            pygame.draw.rect(screen, (200,0,0), player)
            pygame.draw.circle(screen, (0,0,0), (player.x+10, player.bottom), 6)
            pygame.draw.circle(screen, (0,0,0), (player.x+30, player.bottom), 6)
        elif vehicle == 'boat':
            pygame.draw.rect(screen, (160,80,40), player)
            pygame.draw.polygon(screen, (200,50,50), [(player.centerx-10, player.y), (player.centerx+10, player.y), (player.centerx, player.y-10)])
        else:
            pygame.draw.ellipse(screen, (220,220,0), player)
            pygame.draw.polygon(screen, (180,0,0), [(player.right, player.centery), (player.right+12, player.centery-8), (player.right+12, player.centery+8)])

        # HUD: points
        points_txt = FONT.render(f'Points: {points}', True, (255,255,255))
        screen.blit(points_txt, (10,10))

        # If points drop to zero or below, show lose and return to menu
        if points <= 0:
            lose = BIG.render('You lost! Points reached 0.', True, (255,50,50))
            screen.blit(lose, (WIDTH//2 - lose.get_width()//2, HEIGHT//2 - 20))
            pygame.display.flip()
            pygame.time.wait(1500)
            return

        pygame.display.flip()


if __name__ == '__main__':
    while True:
        v = main_menu()
        run_game(v)
