# 3D Stunt Game (using Pygame, 2.5D simulation, all-in-one file, pixel-perfect upscaling)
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
33
WIDTH, HEIGHT = 800, 480  # Output window size
LOGICAL_WIDTH, LOGICAL_HEIGHT = 320, 180  # Lower pixel density, upscaled for crisp look
SCALE_X = WIDTH // LOGICAL_WIDTH
SCALE_Y = HEIGHT // LOGICAL_HEIGHT

VEHICLES = [
    {"name": "BMX", "color": (100, 200, 255)},
    {"name": "Motorbike", "color": (200, 100, 100)},
    {"name": "Monster Truck", "color": (100, 255, 100)}
]
STUNTS = [
    {"name": "Backflip", "points": 100, "angle": 360},
    {"name": "Frontflip", "points": 120, "angle": -360},
    {"name": "360 Spin", "points": 150, "angle": 360},
    {"name": "Double Flip", "points": 200, "angle": 720},
    {"name": "Superman", "points": 180, "angle": 0}
]
VEHICLE_COLORS = {
    "BMX": (100, 200, 255),
    "Motorbike": (200, 100, 100),
    "Monster Truck": (100, 255, 100)
}

class StuntRider:
    def __init__(self, x, y, vehicle):
        self.x = x
        self.y = y
        self.base_y = y
        self.vehicle = vehicle
        self.angle = 0
        self.vy = 0
        self.in_air = False
        self.stunt = None
        self.stunt_progress = 0
        self.score = 0
    def start_stunt(self, stunt):
        if not self.in_air:
            self.in_air = True
            self.vy = -10
            self.stunt = stunt
            self.stunt_progress = 0
    def update(self, dt):
        if self.in_air:
            self.y += self.vy
            self.vy += 0.5  # gravity
            if self.stunt:
                self.angle += self.stunt["angle"] * dt * 2
                self.stunt_progress += dt
            if self.y >= self.base_y:
                self.y = self.base_y
                self.vy = 0
                self.in_air = False
                if self.stunt:
                    self.score += self.stunt["points"]
                self.stunt = None
                self.angle = 0
    def draw(self, surf):
        draw_vehicle_3d(surf, int(self.x), int(self.y), self.vehicle, self.angle)

def draw_vehicle_3d(surf, x, y, vehicle, angle=0):
    # Draw to a small surface, then rotate and blit to logical surface
    v_surf = pygame.Surface((32, 16), pygame.SRCALPHA)
    color = VEHICLE_COLORS[vehicle]
    shadow_color = (30, 30, 30)
    # Shadow
    pygame.draw.ellipse(v_surf, shadow_color, (0, 10, 32, 5))
    # Body
    pygame.draw.rect(v_surf, color, (4, 3, 24, 8), border_radius=4)
    # Wheels
    pygame.draw.ellipse(v_surf, (60,60,60), (0, 7, 8, 8))
    pygame.draw.ellipse(v_surf, (60,60,60), (24, 7, 8, 8))
    # Handlebar for bikes
    if vehicle != "Monster Truck":
        pygame.draw.line(v_surf, (0,0,0), (6, 4), (26, 4), 2)
    # Monster truck extra wheels
    if vehicle == "Monster Truck":
        pygame.draw.ellipse(v_surf, (40,40,40), (0, 3, 6, 6))
        pygame.draw.ellipse(v_surf, (40,40,40), (26, 3, 6, 6))
    # Rotate for 3D effect
    rotated = pygame.transform.rotate(v_surf, angle)
    rect = rotated.get_rect(center=(x, y))
    surf.blit(rotated, rect)

def main_menu():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("3D Stunts Simulator")
    font = pygame.font.SysFont(None, 32)
    small_font = pygame.font.SysFont(None, 18)
    selected = 0
    while True:
        logical_surface = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT))
        logical_surface.fill((30, 30, 40))
        title = font.render("3D Stunts Simulator", True, (255, 255, 0))
        logical_surface.blit(title, (LOGICAL_WIDTH//2 - title.get_width()//2, 20))
        menu_items = ["Start Game", "Quit"]
        for i, item in enumerate(menu_items):
            color = (255, 255, 255) if i == selected else (180, 180, 180)
            text = font.render(item, True, color)
            logical_surface.blit(text, (LOGICAL_WIDTH//2 - text.get_width()//2, 60 + i*40))
        screen.blit(pygame.transform.scale(logical_surface, (WIDTH, HEIGHT)), (0,0))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(menu_items)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(menu_items)
                elif event.key == pygame.K_RETURN:
                    if selected == 0:
                        vehicle = vehicle_select_menu(screen, font, small_font)
                        start_game(vehicle)
                    elif selected == 1:
                        pygame.quit()
                        sys.exit()

def vehicle_select_menu(screen, font, small_font):
    selected = 0
    while True:
        logical_surface = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT))
        logical_surface.fill((30, 30, 40))
        title = font.render("Choose Your Vehicle", True, (255, 255, 0))
        logical_surface.blit(title, (LOGICAL_WIDTH//2 - title.get_width()//2, 20))
        for i, v in enumerate(VEHICLES):
            color = v["color"] if i == selected else (100, 100, 100)
            rect = pygame.Rect(LOGICAL_WIDTH//2-50, 60 + i*40, 100, 30)
            pygame.draw.rect(logical_surface, color, rect, 0 if i == selected else 2)
            name = small_font.render(v["name"], True, (0,0,0))
            logical_surface.blit(name, (rect.x+10, rect.y+7))
        screen.blit(pygame.transform.scale(logical_surface, (WIDTH, HEIGHT)), (0,0))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_UP:
                    selected = (selected - 1) % len(VEHICLES)
                elif event.key == pygame.K_DOWN:
                    selected = (selected + 1) % len(VEHICLES)
                elif event.key == pygame.K_RETURN:
                    return VEHICLES[selected]["name"]

def start_game(vehicle):
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    logical_surface = pygame.Surface((LOGICAL_WIDTH, LOGICAL_HEIGHT))
    font = pygame.font.SysFont(None, 16)
    clock = pygame.time.Clock()
    timer = 40
    player = StuntRider(LOGICAL_WIDTH//4, LOGICAL_HEIGHT//2+30, vehicle)
    ai = StuntRider(3*LOGICAL_WIDTH//4, LOGICAL_HEIGHT//2+30, vehicle)
    ai_stunt_timer = 0
    running = True
    while running:
        dt = clock.tick(60) / 1.5 / 60
        timer -= dt
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                for i, stunt in enumerate(STUNTS):
                    if event.key == getattr(pygame, f'K_{i+1}'):
                        player.start_stunt(stunt)
        player.update(dt)
        # AI does random stunts
        if ai_stunt_timer <= 0 and timer > 0 and not ai.in_air:
            ai.start_stunt(random.choice(STUNTS))
            ai_stunt_timer = random.uniform(0.7, 1.5)
        else:
            ai_stunt_timer -= dt
        ai.update(dt)
        logical_surface.fill((40, 60, 90))
        # Draw player and AI vehicles (with 3D effect)
        player.draw(logical_surface)
        ai.draw(logical_surface)
        # Draw UI
        timer_text = font.render(f"Time: {int(timer)}s", True, (255,255,255))
        logical_surface.blit(timer_text, (LOGICAL_WIDTH//2 - timer_text.get_width()//2, 5))
        player_text = font.render(f"Player: {player.score}", True, (255,255,0))
        ai_text = font.render(f"AI: {ai.score}", True, (0,255,255))
        logical_surface.blit(player_text, (10, 5))
        logical_surface.blit(ai_text, (LOGICAL_WIDTH-10-ai_text.get_width(), 5))
        stunt_instr = font.render("Stunts: 1-Backflip 2-Frontflip 3-360 4-Double 5-Superman", True, (255,255,255))
        logical_surface.blit(stunt_instr, (LOGICAL_WIDTH//2 - stunt_instr.get_width()//2, LOGICAL_HEIGHT-18))
        if timer <= 0:
            winner = "Player" if player.score > ai.score else ("AI" if ai.score > player.score else "Draw")
            end_text = font.render(f"{winner} Wins!", True, (255,255,0))
            logical_surface.blit(end_text, (LOGICAL_WIDTH//2 - end_text.get_width()//2, LOGICAL_HEIGHT//2-8))
            screen.blit(pygame.transform.scale(logical_surface, (WIDTH, HEIGHT)), (0,0))
            pygame.display.flip()
            pygame.time.wait(2500)
            running = False
        # Upscale for crisp pixel look
        screen.blit(pygame.transform.scale(logical_surface, (WIDTH, HEIGHT)), (0,0))
        pygame.display.flip()
    # Return to menu after game
    main_menu()

if __name__ == "__main__":
    main_menu()
