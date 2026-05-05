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

# Initialize pygame
pygame.init()

# Screen dimensions
WIDTH, HEIGHT = 480, 320
CELL = 20

# Colors
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
PLAYER_COLOR = (0, 200, 255)
MONSTER_COLOR = (255, 50, 50)
PLATFORM_COLOR = (100, 255, 100)

# Set up display
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Monster Killer Platformer')
clock = pygame.time.Clock()

# Player
player = pygame.Rect(40, HEIGHT - 2*CELL, CELL, CELL)
player_vel = [0, 0]
grav = 1
jump_power = -15
on_ground = False

# Monster (dragon: high quality pixel art, multiple monsters)
class Dragon:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = CELL*4
        self.height = CELL*3
        self.alive = True
        self.dir = -1  # -1: left, 1: right
        self.speed = 2
        self.attack_cooldown = 0
    def get_rects(self):
        # More detailed pixel art using rectangles
        body = pygame.Rect(self.x + CELL, self.y + CELL, CELL*2, CELL)  # body
        head = pygame.Rect(self.x + CELL*3, self.y, CELL, CELL*2)       # head
        tail = pygame.Rect(self.x, self.y + CELL, CELL, CELL)           # tail
        leg1 = pygame.Rect(self.x + CELL, self.y + CELL*2, CELL//2, CELL)
        leg2 = pygame.Rect(self.x + CELL*2, self.y + CELL*2, CELL//2, CELL)
        horn1 = pygame.Rect(self.x + CELL*3, self.y, CELL//2, CELL//2)
        horn2 = pygame.Rect(self.x + CELL*3 + CELL//2, self.y, CELL//2, CELL//2)
        eye = pygame.Rect(self.x + CELL*3 + 2, self.y + CELL//2, 4, 4)
        return [body, head, tail, leg1, leg2, horn1, horn2, eye]
    def move_towards(self, px):
        if not self.alive:
            return
        if abs(self.x - px) > 10:
            self.x += self.speed * (1 if self.x < px else -1)
    def attack(self, player_rect):
        if not self.alive:
            return False
        for r in self.get_rects():
            if r.colliderect(player_rect):
                return True
        return False

# Platforms
platforms = [pygame.Rect(0, HEIGHT - CELL, WIDTH, CELL), pygame.Rect(120, HEIGHT - 80, 120, CELL), pygame.Rect(300, HEIGHT - 150, 100, CELL)]

# Sword
sword_active = False
sword_rect = pygame.Rect(0, 0, CELL, CELL//2)

# Dragons
dragons = [Dragon(WIDTH + 100, HEIGHT - 3*CELL)]
spawn_x = WIDTH + 100
level_scroll = 0

# Camera offset for scrolling
camera_x = 0

def main_menu():
    while True:
        screen.fill(BLACK)
        font = pygame.font.SysFont(None, 48)
        title = font.render('Monster Killer', True, MONSTER_COLOR)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//3))
        font2 = pygame.font.SysFont(None, 32)
        msg = font2.render('Press SPACE to Start', True, WHITE)
        screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return

def game_loop():
    global player, player_vel, on_ground, platforms, sword_active, sword_rect, dragons, camera_x
    player = pygame.Rect(40, HEIGHT - 2*CELL, CELL, CELL)
    player_vel = [0, 0]
    on_ground = False
    platforms = [pygame.Rect(0, HEIGHT - CELL, WIDTH, CELL), pygame.Rect(120, HEIGHT - 80, 120, CELL), pygame.Rect(300, HEIGHT - 150, 100, CELL)]
    sword_active = False
    sword_rect = pygame.Rect(0, 0, CELL, CELL//2)
    dragons = [Dragon(WIDTH + 100, HEIGHT - 3*CELL)]
    camera_x = 0
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    player_vel[0] = -5
                elif event.key == pygame.K_RIGHT:
                    player_vel[0] = 5
                elif event.key == pygame.K_SPACE and on_ground:
                    player_vel[1] = jump_power
                elif event.key == pygame.K_s:
                    sword_active = True
            elif event.type == pygame.KEYUP:
                if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    player_vel[0] = 0
                elif event.key == pygame.K_s:
                    sword_active = False

        # Gravity
        player_vel[1] += grav
        if player_vel[1] > 10:
            player_vel[1] = 10

        # Move player
        player.x += player_vel[0]
        player.y += player_vel[1]

        # Camera follows player only when moving right
        if player.x > WIDTH // 2:
            camera_dx = player.x - WIDTH // 2
            camera_x += camera_dx
            player.x = WIDTH // 2
            # Move platforms and dragons left by camera_dx
            for plat in platforms:
                plat.x -= camera_dx
            for dragon in dragons:
                dragon.x -= camera_dx

        # Platform collision
        on_ground = False
        for plat in platforms:
            if player.colliderect(plat) and player_vel[1] >= 0:
                player.bottom = plat.top
                player_vel[1] = 0
                on_ground = True

        # Keep player in bounds
        if player.left < 0:
            player.left = 0
        if player.right > WIDTH:
            player.right = WIDTH
        if player.top > HEIGHT:
            return  # Player fell, restart

        # Generate new platforms and dragons only if player is near the right edge
        if platforms[-1].right < WIDTH*2:
            new_y = HEIGHT - random.choice([CELL, 80, 150, 200])
            new_len = random.choice([100, 120, 140, 160])
            new_plat = pygame.Rect(platforms[-1].right + 40, new_y, new_len, CELL)
            platforms.append(new_plat)
            # 60% chance to spawn a dragon
            if random.random() < 0.6:
                dragons.append(Dragon(new_plat.x + new_len//2, new_y - 2*CELL))

        # Remove offscreen platforms and dragons
        platforms[:] = [p for p in platforms if p.right > 0]
        dragons[:] = [d for d in dragons if d.x + d.width > 0]

        # Move dragons and check for attack
        for dragon in dragons:
            if dragon.alive:
                dragon.move_towards(player.x)
                if dragon.attack(player):
                    return  # Player hit, restart

        # Sword position (in front of player)
        if sword_active:
            if player_vel[0] >= 0:
                sword_rect.x = player.right
            else:
                sword_rect.x = player.left - sword_rect.width
            sword_rect.y = player.y + CELL//4
        else:
            sword_rect.x = -100  # hide offscreen
            sword_rect.y = -100

        # Dragon collision (only sword can kill)
        for dragon in dragons:
            if dragon.alive and sword_active:
                for part in dragon.get_rects():
                    if sword_rect.colliderect(part):
                        dragon.alive = False
                        break

        # Draw everything
        screen.fill(BLACK)
        for plat in platforms:
            pygame.draw.rect(screen, PLATFORM_COLOR, plat)
        pygame.draw.rect(screen, PLAYER_COLOR, player)
        if sword_active:
            pygame.draw.rect(screen, WHITE, sword_rect)
        for dragon in dragons:
            if dragon.alive:
                for part in dragon.get_rects():
                    pygame.draw.rect(screen, MONSTER_COLOR, part)
                # Add more pixel details for higher quality (HD) dragon
                # Fire breath
                if random.random() < 0.1:
                    fire = pygame.Rect(dragon.x + CELL*4, dragon.y + CELL, CELL, CELL//2)
                    pygame.draw.rect(screen, (255, 180, 0), fire)
                # Wings
                wing1 = pygame.Rect(dragon.x + CELL, dragon.y + CELL//2, CELL, CELL//2)
                wing2 = pygame.Rect(dragon.x + CELL*2, dragon.y + CELL//2, CELL, CELL//2)
                pygame.draw.rect(screen, (180, 180, 255), wing1)
                pygame.draw.rect(screen, (180, 180, 255), wing2)
            else:
                for part in dragon.get_rects():
                    pygame.draw.rect(screen, (120,120,120), part)
        pygame.display.flip()
        clock.tick(30)

if __name__ == '__main__':
    while True:
        main_menu()
        game_loop()
