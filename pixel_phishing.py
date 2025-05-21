import pygame
import sys
import random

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
        self.x = random.randint(60, WIDTH-60)
        self.y = random.randint(HEIGHT//2, HEIGHT-40)
        self.dir = random.choice([-1, 1])
        self.speed = random.randint(1, 3)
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
        if self.x < 40 or self.x > WIDTH-40:
            self.dir *= -1
        if self.type == 'jellyfish':
            # Jellyfish float up and down
            self.y += random.choice([-1, 0, 1])
            if self.y < HEIGHT//2:
                self.y = HEIGHT//2
            if self.y > HEIGHT-40:
                self.y = HEIGHT-40
    def draw(self, surf):
        if self.type == 'jellyfish':
            # Draw jellyfish: head (ellipse) and tentacles
            pygame.draw.ellipse(surf, self.color, (self.x, self.y, CELL*2, CELL*2))
            for t in range(3):
                pygame.draw.line(surf, self.color, (self.x+CELL+t*CELL//2, self.y+CELL*2), (self.x+CELL+t*CELL//2, self.y+CELL*3), 2)
        else:
            for i in range(self.size):
                pygame.draw.rect(surf, self.color, (self.x + i*self.dir*CELL, self.y, CELL, CELL))
            pygame.draw.rect(surf, self.color, (self.x - self.dir*CELL, self.y + CELL//2, CELL, CELL//2))
            if self.type == 'shark':
                pygame.draw.polygon(surf, (100, 100, 100), [(self.x + 6*self.dir*CELL, self.y), (self.x + 8*self.dir*CELL, self.y-8), (self.x + 10*self.dir*CELL, self.y)])
                pygame.draw.circle(surf, (0,0,0), (int(self.x + 10*self.dir*CELL), self.y+CELL//2), 2)
            elif self.type == 'whale':
                pygame.draw.rect(surf, (80, 80, 200), (self.x - self.dir*CELL, self.y + CELL, CELL*3, CELL))
                pygame.draw.circle(surf, (255,255,255), (int(self.x + 15*self.dir*CELL), self.y+CELL//2), 3)

fishes = [Fish() for _ in range(10)]

score = 0

font = pygame.font.SysFont(None, 32)

def reset_bait():
    global line_x, line_y, bait_dropped, catching
    line_x = boat_x
    line_y = boat_y + 20
    bait_dropped = False
    catching = False

def main_menu():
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

def animate_catch(fish):
    # Animate the fish being pulled up to the boat
    steps = max(10, abs(int((line_y - boat_y) // 8)))
    fx, fy = fish.x, fish.y
    for i in range(steps):
        t = i / steps
        curr_y = int(fy - t * (fy - boat_y))
        curr_x = int(fx - t * (fx - boat_x))
        screen.fill(WATER)
        # Draw boat
        pygame.draw.rect(screen, BOAT, (boat_x-24, boat_y, 48, 16))
        pygame.draw.rect(screen, (80, 80, 80), (boat_x-8, boat_y-12, 16, 12))
        # Draw line
        pygame.draw.line(screen, LINE, (boat_x, boat_y+8), (curr_x, curr_y), 2)
        pygame.draw.circle(screen, BAIT, (curr_x, curr_y), 5)
        fish_draw = Fish()
        fish_draw.x, fish_draw.y, fish_draw.size, fish_draw.color, fish_draw.type = curr_x, curr_y, fish.size, fish.color, fish.type
        fish_draw.draw(screen)
        # Draw other fish
        for f in fishes:
            if f != fish:
                f.draw(screen)
        # Draw score
        score_text = font.render(f'Score: {score}', True, (0,0,0))
        screen.blit(score_text, (10, 10))
        pygame.display.flip()
        clock.tick(60)

def game_loop():
    global bait_dropped, catching, score, line_x, line_y
    reset_bait()
    while True:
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
        # Move bait
        if bait_dropped and not catching:
            if line_y < HEIGHT - 40:
                line_y += 8
            # Check for catch while bait is in water
            for fish in fishes:
                if abs(fish.x - line_x) < 16 and abs(fish.y - line_y) < 16:
                    if fish.type == 'jellyfish':
                        score -= 10
                    else:
                        score += 1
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
                    if abs(fish.x - line_x) < 16 and abs(fish.y - line_y) < 16:
                        if fish.type == 'jellyfish':
                            score -= 10
                        else:
                            score += 1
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
        # Draw boat
        pygame.draw.rect(screen, BOAT, (boat_x-24, boat_y, 48, 16))
        pygame.draw.rect(screen, (80, 80, 80), (boat_x-8, boat_y-12, 16, 12))  # mast
        # Draw line
        if bait_dropped or catching:
            pygame.draw.line(screen, LINE, (boat_x, boat_y+8), (line_x, line_y), 2)
            pygame.draw.circle(screen, BAIT, (line_x, line_y), 5)
        # Draw fish
        for fish in fishes:
            fish.draw(screen)
        # Draw score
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
