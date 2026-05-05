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

pygame.init()

WIDTH, HEIGHT = 800, 600  # Slightly larger for more pixel density
CELL = 6  # Smaller cell for higher pixel density

# Colors
WATER = (30, 144, 255)
LINE = (200, 200, 200)
FISH_COLORS = [(255, 100, 100), (255, 255, 100), (100, 255, 100), (100, 255, 255), (255, 100, 255)]
BOAT = (120, 70, 20)
BAIT = (255, 255, 255)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption('Pixel Phishing')
clock = pygame.time.Clock()

# Boat and line
boat_x = WIDTH // 2
boat_y = 60
line_x = boat_x
line_y = boat_y + 20
bait_dropped = False
catching = False

# Fish
class Fish:
    def __init__(self):
        # Spawn from left or right
        side = random.choice(['left', 'right'])
        if side == 'left':
            self.x = 0
            self.dir = 1
        else:
            self.x = WIDTH
            self.dir = -1
        self.y = random.randint(HEIGHT//2, HEIGHT-40)
        self.speed = random.randint(1, 3)
        self.swim_offset = random.randint(0, 100)  # For swim animation phase
        self.swim_phase = 0
        # Add more variety: normal, big, shark, whale, jellyfish
        fish_type = random.choices(
            ['normal', 'big', 'shark', 'whale', 'jellyfish'],
            weights=[50, 15, 10, 10, 15]
        )[0]
        if fish_type == 'normal':
            self.size = random.randint(3, 5)
            self.color = random.choice(FISH_COLORS)
            self.type = 'normal'
        elif fish_type == 'big':
            self.size = random.randint(7, 10)
            self.color = (100, 100, 255)
            self.type = 'big'
        elif fish_type == 'shark':
            self.size = 12
            self.color = (180, 180, 180)
            self.type = 'shark'
        elif fish_type == 'whale':
            self.size = 20
            self.color = (60, 60, 180)
            self.type = 'whale'
        else:  # jellyfish
            self.size = 6
            self.color = (200, 100, 255)
            self.type = 'jellyfish'

    def move(self):
        self.x += self.dir * self.speed
        self.swim_phase = (self.swim_phase + 1) % 60
        # Remove fish if out of bounds (for respawn)
        if self.x < -40 or self.x > WIDTH + 40:
            fishes.remove(self)
            fishes.append(Fish())
            return
        if self.type == 'jellyfish':
            # Jellyfish float up and down
            self.y += random.choice([-1, 0, 1])
            # Swim towards the hook on both x and y if bait is in water
            if bait_dropped or catching:
                dx = line_x - self.x
                dy = line_y - self.y
                if abs(dx) > 1:
                    self.x += 1 if dx > 0 else -1
                if abs(dy) > 1:
                    self.y += 1 if dy > 0 else -1
            # Respect vertical borders
            if self.y < HEIGHT/2:
                self.y = HEIGHT/2
            if self.y > HEIGHT - CELL*2:
                self.y = HEIGHT - CELL*2
        else:
            # More balanced vertical movement: less bias to go down
            swim_pattern = random.choices([-2, -1, 0, 1, 2], weights=[1, 2, 4, 2, 1])[0]
            wave = int(2 * math.sin((self.swim_phase + self.swim_offset) * 0.15))
            self.y += swim_pattern + wave
            # Respect vertical borders
            if self.y > HEIGHT - CELL:
                self.y = HEIGHT - CELL
            if self.y < HEIGHT/2:
                self.y = HEIGHT/2
        # Remove fish if out of bounds (for respawn)
        if self.x < -40 or self.x > WIDTH + 40:
            fishes.remove(self)
            fishes.append(Fish())

    def draw(self, surf):
        if self.type == 'jellyfish':
            # Draw jellyfish: head (ellipse) and tentacles
            pygame.draw.ellipse(surf, self.color, (self.x, self.y, CELL*2, CELL*2))
            for t in range(3):
                pygame.draw.line(surf, self.color, (self.x+CELL+t*CELL//2, self.y+CELL*2), (self.x+CELL+t*CELL//2, self.y+CELL*3), 2)
        else:
            # More detailed pixel art fish
            # Body main
            for i in range(self.size):
                pygame.draw.rect(surf, self.color, (self.x + i*self.dir*CELL, self.y, CELL, CELL))
            # Tail (animated, triangle)
            tail_phase = int(2 * math.sin((self.swim_phase + self.swim_offset) * 0.2))
            tail_points = [
                (self.x - self.dir*CELL, self.y + CELL//2 + tail_phase),
                (self.x - self.dir*CELL, self.y + CELL + tail_phase),
                (self.x - self.dir*CELL*2, self.y + CELL//2 + tail_phase//2)
            ]
            pygame.draw.polygon(surf, self.color, tail_points)
            # Eye (2x2 px)
            eye_x = int(self.x + (self.size-1)*self.dir*CELL + (CELL//2 if self.dir > 0 else CELL//4))
            eye_y = int(self.y + CELL//3)
            pygame.draw.rect(surf, (0,0,0), (eye_x, eye_y, 2, 2))
            # Fins (pixel art, 2-5 px)
            fin_color = (min(self.color[0]+40,255), min(self.color[1]+40,255), min(self.color[2]+40,255))
            for f in range(2, self.size-1, 2):
                pygame.draw.polygon(surf, fin_color, [
                    (self.x + f*self.dir*CELL, self.y + CELL//2),
                    (self.x + f*self.dir*CELL + self.dir*2, self.y + CELL//2 + 4),
                    (self.x + f*self.dir*CELL, self.y + CELL//2 + 6)
                ])
            # Special details
            if self.type == 'shark':
                # Dorsal fin
                pygame.draw.polygon(surf, (100, 100, 100), [
                    (self.x + 6*self.dir*CELL, self.y),
                    (self.x + 8*self.dir*CELL, self.y-8),
                    (self.x + 10*self.dir*CELL, self.y)
                ])
                # Shark mouth (red, 3px)
                pygame.draw.rect(surf, (200,0,0), (self.x + (self.size-1)*self.dir*CELL, self.y+CELL-2, 3, 2))
            elif self.type == 'whale':
                # Whale belly (lighter blue, 4px)
                pygame.draw.rect(surf, (120, 120, 255), (self.x + 2*self.dir*CELL, self.y + CELL, CELL*3, 4))
                # Whale spout (white, 2px)
                pygame.draw.rect(surf, (255,255,255), (self.x + (self.size-2)*self.dir*CELL, self.y-4, 2, 4))

fishes = [Fish() for _ in range(10)]

score = 0

font = pygame.font.SysFont(None, 32)

def reset_bait():
    """Resets the bait position and state."""
    global line_x, line_y, bait_dropped, catching
    line_x = boat_x
    line_y = boat_y + 20
    bait_dropped = False
    catching = False

def main_menu():
    """Displays the main menu and waits for the player to start the game."""
    while True:
        screen.fill(WATER)
        title = font.render('Pixel Phishing', True, (0,0,0))
        msg = font.render('Press SPACE to Fish!', True, (0,0,0))
        screen.blit(title, (WIDTH//2 - title.get_width()//2, HEIGHT//3))
        screen.blit(msg, (WIDTH//2 - msg.get_width()//2, HEIGHT//2))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return

DEBUG = False  # Debug mode toggle

def draw_hook(surf, x, y):
    """Draws the fishing hook (arc and line) at (x, y)."""
    pygame.draw.arc(surf, (80, 80, 120), (x-6, y-6, 12, 12), math.pi/2, 2*math.pi, 2)
    pygame.draw.line(surf, (80, 80, 120), (x, y+6), (x+3, y+10), 2)

def draw_boat():
    # Draw a more detailed pixel art boat
    # Hull
    pygame.draw.rect(screen, (120, 70, 20), (boat_x-32, boat_y+8, 64, 16))
    pygame.draw.polygon(screen, (100, 60, 10), [
        (boat_x-32, boat_y+24), (boat_x+32, boat_y+24), (boat_x+24, boat_y+16), (boat_x-24, boat_y+16)
    ])
    # Shadow under boat
    pygame.draw.ellipse(screen, (60, 90, 120, 80), (boat_x-28, boat_y+22, 56, 10))
    # Deck
    pygame.draw.rect(screen, (180, 120, 60), (boat_x-24, boat_y, 48, 12))
    # Mast
    pygame.draw.rect(screen, (80, 80, 80), (boat_x-2, boat_y-28, 4, 28))
    # Sail
    pygame.draw.polygon(screen, (255, 255, 255), [
        (boat_x, boat_y-28), (boat_x+18, boat_y-10), (boat_x, boat_y-10)
    ])
    # Cabin
    pygame.draw.rect(screen, (200, 200, 200), (boat_x-10, boat_y+2, 20, 8))

# --- Utility Functions ---
def get_fish_hitbox(fish):
    """Returns the pygame.Rect hitbox for a given fish object, correctly offset for direction."""
    if fish.type == 'whale':
        w, h = CELL*fish.size, CELL*2
    elif fish.type in ('shark', 'big'):
        w, h = CELL*fish.size, int(CELL*1.5)
    elif fish.type == 'jellyfish':
        w, h = CELL*2, CELL*2
    else:
        w, h = CELL*fish.size, CELL
    # Offset x for fish coming from the right
    x = fish.x
    if hasattr(fish, 'dir') and fish.dir == -1 and fish.type != 'jellyfish':
        x = fish.x - w + CELL
    return pygame.Rect(x, fish.y, w, h)

def draw_debug_boxes(fishes, bait_rect, surf):
    """Draws debug rectangles for fish and bait if DEBUG is enabled."""
    for f in fishes:
        pygame.draw.rect(surf, (255,0,0), get_fish_hitbox(f), 1)
    pygame.draw.rect(surf, (0,255,0), bait_rect, 1)

def animate_catch(fish):
    """Animate the fish being pulled up to the boat."""
    steps = max(10, abs(int((line_y - boat_y) // 8)))
    fx, fy = fish.x, fish.y
    for i in range(steps):
        t = i / steps
        curr_y = int(fy - t * (fy - boat_y))
        curr_x = int(fx - t * (fx - boat_x))
        screen.fill(WATER)
        for w in range(0, WIDTH, 32):
            pygame.draw.arc(screen, (100, 180, 255), (w, boat_y+28, 32, 8), 0, math.pi, 2)
        draw_boat()
        pygame.draw.line(screen, LINE, (boat_x, boat_y-10), (curr_x, curr_y), 2)
        draw_hook(screen, curr_x, curr_y)
        # Draw the caught fish
        fish_draw = Fish()
        fish_draw.x, fish_draw.y, fish_draw.size, fish_draw.color, fish_draw.type = curr_x, curr_y, fish.size, fish.color, fish.type
        fish_draw.draw(screen)
        # Draw other fish
        for f in fishes:
            if f != fish:
                f.draw(screen)
        # Debug: show collision boxes
        if DEBUG:
            bait_rect = pygame.Rect(curr_x-4, curr_y-4, 8, 8)
            draw_debug_boxes(fishes, bait_rect, screen)
        # Draw score
        score_text = font.render(f'Score: {score}', True, (0,0,0))
        screen.blit(score_text, (10, 10))
        pygame.display.flip()
        clock.tick(60)

def game_loop():
    global bait_dropped, catching, score, line_x, line_y, DEBUG
    reset_bait()
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if not bait_dropped:
                        bait_dropped = True
                    elif not catching:
                        catching = True
                elif event.key == pygame.K_d:
                    DEBUG = not DEBUG
        # Move bait
        if bait_dropped and not catching:
            if line_y < HEIGHT - 40:
                line_y += 8
            # Check for catch while bait is in water
            for fish in fishes:
                hitbox = get_fish_hitbox(fish)
                bait_rect = pygame.Rect(line_x-4, line_y-4, 8, 8)
                if hitbox.colliderect(bait_rect):
                    if fish.type == 'jellyfish':
                        score -= 10
                    else:
                        reward = {'normal': 1, 'big': 2, 'shark': 3, 'whale': 5}.get(fish.type, 1)
                        score += reward
                    fishes.remove(fish)
                    animate_catch(fish)
                    fishes.append(Fish())
                    reset_bait()
                    break
        elif catching and line_y > boat_y + 20:
            line_y -= 12
        else:
            if catching:
                for fish in fishes:
                    hitbox = get_fish_hitbox(fish)
                    bait_rect = pygame.Rect(line_x-4, line_y-4, 8, 8)
                    if hitbox.colliderect(bait_rect):
                        if fish.type == 'jellyfish':
                            score -= 10
                        else:
                            reward = {'normal': 1, 'big': 2, 'shark': 3, 'whale': 5}.get(fish.type, 1)
                            score += reward
                        fishes.remove(fish)
                        animate_catch(fish)
                        fishes.append(Fish())
                        break
            reset_bait()
        # Move fish
        for fish in fishes:
            fish.move()
        # Draw
        screen.fill(WATER)
        for w in range(0, WIDTH, 32):
            pygame.draw.arc(screen, (100, 180, 255), (w, boat_y+28, 32, 8), 0, math.pi, 2)
        draw_boat()
        if bait_dropped or catching:
            pygame.draw.line(screen, LINE, (boat_x, boat_y+8), (line_x, line_y), 2)
            draw_hook(screen, line_x, line_y)
        for fish in fishes:
            fish.draw(screen)
        if DEBUG:
            bait_rect = pygame.Rect(line_x-4, line_y-4, 8, 8)
            draw_debug_boxes(fishes, bait_rect, screen)
        score_text = font.render(f'Score: {score}', True, (0,0,0))
        screen.blit(score_text, (10, 10))
        pygame.display.flip()
        clock.tick(30)

def main():
    while True:
        main_menu()
        game_loop()

if __name__ == '__main__':
    main()
