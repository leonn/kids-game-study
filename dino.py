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

WIDTH, HEIGHT = 800, 400
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GREEN = (0, 200, 0)
RED = (200, 0, 0)
YELLOW = (200, 200, 0)
BLUE = (0, 100, 255)
ORANGE = (255, 140, 0)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Dino Fighter!')
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)

# --- Load pixel art images ---
def load_image(path, size):
    try:
        img = pygame.image.load(path).convert_alpha()
        return pygame.transform.scale(img, size)
    except Exception:
        return None

def create_pixel_dino(color):
    surf = pygame.Surface((48, 48), pygame.SRCALPHA)
    # Body
    pygame.draw.rect(surf, color, (10, 20, 28, 18))
    # Head
    pygame.draw.rect(surf, color, (30, 10, 14, 14))
    # Tail
    pygame.draw.polygon(surf, color, [(10, 28), (0, 32), (10, 36)])
    # Legs
    pygame.draw.rect(surf, (60, 60, 60), (14, 36, 6, 10))
    pygame.draw.rect(surf, (60, 60, 60), (28, 36, 6, 10))
    # Eye
    pygame.draw.rect(surf, (0, 0, 0), (38, 16, 3, 3))
    return surf

DINO1_IMG = load_image('dino1.png', (48, 48)) or create_pixel_dino(GREEN)
DINO2_IMG = load_image('dino2.png', (48, 48)) or create_pixel_dino(BLUE)
FIREBALL_IMG = load_image('fireball.png', (20, 20))

PLAYER_SIZE = 48
PLAYER_SPEED = 9
JUMP_POWER = 20
GRAVITY = 1.2
FIREBALL_SIZE = 20
FIREBALL_SPEED = 16
MAX_HEALTH = 100

class DinoFighter:
    def __init__(self, x, y, color, facing, img):
        self.rect = pygame.Rect(x, y, PLAYER_SIZE, PLAYER_SIZE)
        self.color = color
        self.facing = facing  # 1 for right, -1 for left
        self.vel_y = 0
        self.on_ground = True
        self.health = MAX_HEALTH
        self.fireballs = []
        self.cooldown = 0
        self.img = img
    def draw(self, opponent_fireballs=None):
        # Draw dino
        if self.img:
            flipped = pygame.transform.flip(self.img, self.facing == -1, False)
            screen.blit(flipped, self.rect)
        else:
            pygame.draw.rect(screen, self.color, self.rect)
        # Draw fireballs, hiding opponent's fireballs if firing
        if opponent_fireballs is not None and self.cooldown > 25:
            # If this dino is firing, conceal opponent's fireballs
            for fb in self.fireballs:
                if FIREBALL_IMG:
                    fb_img = pygame.transform.flip(FIREBALL_IMG, self.facing == -1, False)
                    screen.blit(fb_img, fb)
                else:
                    pygame.draw.ellipse(screen, ORANGE, fb)
        else:
            # Draw all fireballs
            for fb in self.fireballs:
                if FIREBALL_IMG:
                    fb_img = pygame.transform.flip(FIREBALL_IMG, self.facing == -1, False)
                    screen.blit(fb_img, fb)
                else:
                    pygame.draw.ellipse(screen, ORANGE, fb)
    def move(self, dx):
        self.rect.x += dx * self.facing
        self.rect.x = max(0, min(WIDTH - PLAYER_SIZE, self.rect.x))
    def jump(self):
        if self.on_ground:
            self.vel_y = -JUMP_POWER
            self.on_ground = False
    def update(self):
        self.rect.y += self.vel_y
        self.vel_y += GRAVITY
        if self.rect.y >= HEIGHT - PLAYER_SIZE:
            self.rect.y = HEIGHT - PLAYER_SIZE
            self.vel_y = 0
            self.on_ground = True
        # Update fireballs
        for fb in self.fireballs:
            fb.x += FIREBALL_SPEED * self.facing
        self.fireballs = [fb for fb in self.fireballs if 0 <= fb.x <= WIDTH]
        if self.cooldown > 0:
            self.cooldown -= 1
    def attack(self, opponent):
        # Melee attack
        if self.rect.colliderect(opponent.rect):
            opponent.health -= 5
    def fire(self):
        if self.cooldown == 0:
            fb_x = self.rect.centerx + self.facing * PLAYER_SIZE//2
            fb_y = self.rect.centery
            fb = pygame.Rect(fb_x, fb_y, FIREBALL_SIZE, FIREBALL_SIZE)
            self.fireballs.append(fb)
            self.cooldown = 30  # frames
    def fireball_hit(self, opponent):
        for fb in self.fireballs:
            if fb.colliderect(opponent.rect):
                opponent.health -= 15
                self.fireballs.remove(fb)


def draw_health_bar(x, y, health, color):
    pygame.draw.rect(screen, RED, (x, y, 200, 20))
    pygame.draw.rect(screen, color, (x, y, max(0, 2*health), 20))
    pygame.draw.rect(screen, WHITE, (x, y, 200, 20), 2)

def main_menu():
    while True:
        screen.fill(BLACK)
        title = font.render('Dino Fighter!', True, GREEN)
        screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//3))
        msg = font.render('Press SPACE to Start', True, WHITE)
        screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return

def game_loop():
    player = DinoFighter(100, HEIGHT-PLAYER_SIZE, GREEN, 1, DINO1_IMG)
    ai = DinoFighter(WIDTH-220, HEIGHT-PLAYER_SIZE, BLUE, -1, DINO2_IMG)
    ai_timer = 0
    winner = None
    mill_mode = False
    mill_count = 0
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
        keys = pygame.key.get_pressed()
        # Player controls
        if keys[pygame.K_LEFT]:
            player.move(-PLAYER_SPEED)
        if keys[pygame.K_RIGHT]:
            player.move(PLAYER_SPEED)
        if keys[pygame.K_UP]:
            player.jump()
        if keys[pygame.K_SPACE]:
            player.attack(ai)
        if keys[pygame.K_f]:
            player.fire()
        # AI controls (random)
        ai.update()
        if ai_timer == 0:
            ai_action = random.choice(['move_left', 'move_right', 'jump', 'attack', 'fire', 'idle'])
            if ai_action == 'move_left':
                ai.move(-PLAYER_SPEED)
            elif ai_action == 'move_right':
                ai.move(PLAYER_SPEED)
            elif ai_action == 'jump':
                ai.jump()
            elif ai_action == 'attack':
                ai.attack(player)
            elif ai_action == 'fire':
                ai.fire()
            ai_timer = random.randint(10, 25)
        else:
            ai_timer -= 1
        player.update()
        ai.update()
        player.fireball_hit(ai)
        ai.fireball_hit(player)
        # Draw everything
        screen.fill(BLACK)
        player.draw(opponent_fireballs=ai.fireballs)
        ai.draw(opponent_fireballs=player.fireballs)
        draw_health_bar(50, 30, player.health, GREEN)
        draw_health_bar(WIDTH-250, 30, ai.health, BLUE)
        p_label = font.render('YOU', True, WHITE)
        ai_label = font.render('AI', True, WHITE)
        screen.blit(p_label, (50, 5))
        screen.blit(ai_label, (WIDTH-250, 5))
        if player.health <= 0:
            over_text = font.render('AI WINS!', True, YELLOW)
            screen.blit(over_text, (WIDTH//2 - over_text.get_width()//2, HEIGHT//2 - 30))
            pygame.display.flip()
            pygame.time.wait(2500)
            return 'lose'
        if ai.health <= 0:
            if not mill_mode:
                mill_mode = True
                mill_count = 1
                player.health = MAX_HEALTH
            else:
                mill_count += 1
                player.health = min(MAX_HEALTH, player.health + 30)
            ai = DinoFighter(WIDTH-220, HEIGHT-PLAYER_SIZE, BLUE, -1, DINO2_IMG)
        if mill_mode:
            mill_text = font.render(f'DINO Defeated: {mill_count}', True, YELLOW)
            screen.blit(mill_text, (WIDTH//2 - mill_text.get_width()//2, 60))
        pygame.display.flip()
        clock.tick(60)

def main():
    while True:
        main_menu()
        result = game_loop()
        if result == 'lose':
            continue

if __name__ == '__main__':
    main()
