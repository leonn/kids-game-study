# Monster Truck Backflip Game
try:
    import pygame
except Exception:
    print("pygame is required to run this script. Install with: pip install pygame")
    if __name__ == "__main__":
        raise SystemExit(1)
    else:
        pygame = None
import sys

WIDTH, HEIGHT = 800, 400
TRUCK_COLOR = (100, 255, 100)
BG_COLOR = (40, 60, 90)

class MonsterTruck:
    def __init__(self, x, y, color=TRUCK_COLOR):
        self.x = x
        self.y = y
        self.angle = 0
        self.in_air = False
        self.vy = 0
        self.backflipping = False
        self.flip_progress = 0
        self.score = 0
        self.color = color
        self.broken = False
    def start_backflip(self):
        if not self.in_air and not self.broken:
            self.in_air = True
            self.vy = -12
            self.backflipping = True
            self.flip_progress = 0
    def update(self, dt):
        if self.in_air:
            self.y += self.vy
            self.vy += 0.7
            if self.backflipping:
                self.angle += 540 * dt  # 1.5 spins per second
                self.flip_progress += 540 * dt
            if self.y >= HEIGHT-80:
                self.y = HEIGHT-80
                self.vy = 0
                self.in_air = False
                if self.backflipping and self.flip_progress >= 360:
                    self.score += 1
                self.backflipping = False
                self.angle = 0
    def move(self, dx):
        if not self.in_air and not self.broken:
            self.x += dx
            self.x = max(60, min(WIDTH-60, self.x))
    def draw(self, surf):
        truck = pygame.Surface((120, 60), pygame.SRCALPHA)
        if self.broken:
            pygame.draw.rect(truck, (80,80,80), (10, 20, 100, 30), border_radius=10)
        else:
            pygame.draw.rect(truck, self.color, (10, 20, 100, 30), border_radius=10)
        pygame.draw.ellipse(truck, (40,40,40), (0, 40, 40, 20))
        pygame.draw.ellipse(truck, (40,40,40), (80, 40, 40, 20))
        pygame.draw.rect(truck, (0,0,0), (30, 10, 60, 15), 0, border_radius=5)
        # Add a lot of random colored pixels for visual effect
        import random
        for _ in range(2000):
            x = random.randint(0, 119)
            y = random.randint(0, 59)
            color = (
                random.randint(0,255),
                random.randint(0,255),
                random.randint(0,255),
                random.randint(100,255)
            )
            truck.set_at((x, y), color)
        rotated = pygame.transform.rotate(truck, self.angle)
        rect = rotated.get_rect(center=(self.x, self.y))
        surf.blit(rotated, rect)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Monster Truck Backflip!")
    font = pygame.font.SysFont(None, 48)
    clock = pygame.time.Clock()
    player_truck = MonsterTruck(WIDTH//2, HEIGHT-80, (100,255,100))
    other_truck = MonsterTruck(WIDTH//2+200, HEIGHT-80, (255,100,100))
    ai_truck = MonsterTruck(WIDTH//2-200, HEIGHT-80, (100,100,255))
    ai_timer = 0
    player_lives = 20
    ai_lives = 7
    red_direction = 1
    running = True
    while running:
        dt = clock.tick(60) / 60
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_f:
                    player_truck.start_backflip()
                if event.key == pygame.K_b:
                    player_truck.move(20)
                if event.key == pygame.K_n:
                    player_truck.move(-20)
                if event.key == pygame.K_ESCAPE:
                    running = False
        # Red truck moves back and forth
        if not other_truck.broken:
            other_truck.move(2 * red_direction)
            if other_truck.x >= WIDTH-60 or other_truck.x <= 60:
                red_direction *= -1
        # AI logic: move and flip if not broken
        if not ai_truck.in_air and not ai_truck.broken and ai_timer <= 0:
            # Try to move under other_truck if not broken
            if not other_truck.broken and abs(ai_truck.x - other_truck.x) > 10:
                if ai_truck.x < other_truck.x:
                    ai_truck.move(20)
                else:
                    ai_truck.move(-20)
            elif not player_truck.broken and abs(ai_truck.x - player_truck.x) > 10:
                if ai_truck.x < player_truck.x:
                    ai_truck.move(20)
                else:
                    ai_truck.move(-20)
            else:
                ai_truck.start_backflip()
            ai_timer = 30
        else:
            ai_timer -= 1
        player_truck.update(dt)
        other_truck.update(dt)
        ai_truck.update(dt)
        # Player: Check for backflip on top of other truck
        if (player_truck.in_air and not other_truck.in_air and not other_truck.broken and
            abs(player_truck.x - other_truck.x) < 60 and
            player_truck.y < other_truck.y-30 and
            player_truck.backflipping and player_truck.flip_progress >= 360):
            player_truck.score += 10  # Big bonus for breaking
            other_truck.broken = True
            player_truck.backflipping = False
        # Player: Check for backflip on top of AI truck
        if (player_truck.in_air and not ai_truck.in_air and not ai_truck.broken and
            abs(player_truck.x - ai_truck.x) < 60 and
            player_truck.y < ai_truck.y-30 and
            player_truck.backflipping and player_truck.flip_progress >= 360):
            player_truck.score += 10
            ai_lives -= 1
            player_truck.backflipping = False
            if ai_lives <= 0:
                ai_truck.broken = True
        # AI: Check for backflip on player or other truck
        for target, lives, set_lives in [(player_truck, player_lives, lambda v: None), (other_truck, 1, lambda v: None)]:
            if (ai_truck.in_air and not target.in_air and not target.broken and
                abs(ai_truck.x - target.x) < 60 and
                ai_truck.y < target.y-30 and
                ai_truck.backflipping and ai_truck.flip_progress >= 360):
                ai_truck.score += 10
                if target is player_truck:
                    player_lives -= 1
                    # Restart the round: reset all trucks, keep scores and lives
                    pygame.time.wait(1200)
                    main()
                    return
                target.broken = True
                ai_truck.backflipping = False
        # If both AI and other truck are broken, respawn them with more AI lives
        if ai_truck.broken and other_truck.broken:
            ai_lives += 1
            ai_truck.__init__(WIDTH//2-200, HEIGHT-80, (100,100,255))
            other_truck.__init__(WIDTH//2+200, HEIGHT-80, (255,100,100))
        screen.fill(BG_COLOR)
        # Draw ground
        pygame.draw.rect(screen, (60, 120, 60), (0, HEIGHT-40, WIDTH, 40))
        other_truck.draw(screen)
        player_truck.draw(screen)
        ai_truck.draw(screen)
        score_text = font.render(f"You: {player_truck.score}  AI: {ai_truck.score}", True, (255,255,0))
        screen.blit(score_text, (20, 20))
        lives_text = font.render(f"Lives: {player_lives}  Blue Lives: {ai_lives}", True, (255,255,255))
        screen.blit(lives_text, (20, 60))
        instr = font.render("F=Backflip  B/N=Move  ESC=Quit", True, (255,255,255))
        screen.blit(instr, (WIDTH//2-instr.get_width()//2, HEIGHT-60))
        pygame.display.flip()
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
