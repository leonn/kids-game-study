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
pygame.display.set_caption('Pig Corn Chase')
clock = pygame.time.Clock()

# Colors
PIG_COLOR = (255, 180, 120)
CORN_COLOR = (255, 255, 80)
FARMER_COLOR = (80, 40, 0)
SACK_COLOR = (180, 180, 80)
BG_COLOR = (80, 180, 80)
# Pig
pig = pygame.Rect(WIDTH//2, HEIGHT//2, CELL, CELL)
pig_vel = [0, 0]
pig_speed = 25
corn_eaten = 0

# Corn
corns = [pygame.Rect(random.randint(0, WIDTH-CELL), random.randint(0, HEIGHT-CELL), CELL//2, CELL//2) for _ in range(5)]

# Farmers
farmers = []
farmers_active = False
farmer_speed = 3

# Hay sacks
sacks = [pygame.Rect(random.randint(0, WIDTH-CELL), random.randint(0, HEIGHT-CELL), CELL, CELL//2) for _ in range(111)]

font = pygame.font.SysFont(None, 32)

def draw_pig(rect):
    # Pig body
    pygame.draw.ellipse(screen, PIG_COLOR, rect)
    # Snout
    pygame.draw.ellipse(screen, (255,220,180), (rect.x+rect.width//4, rect.y+rect.height//2, rect.width//2, rect.height//3))
    # Eyes
    pygame.draw.circle(screen, (0,0,0), (rect.x+rect.width//3, rect.y+rect.height//3), 4)
    pygame.draw.circle(screen, (0,0,0), (rect.x+2*rect.width//3, rect.y+rect.height//3), 4)
    # Ears
    pygame.draw.polygon(screen, PIG_COLOR, [(rect.x, rect.y), (rect.x+8, rect.y-12), (rect.x+16, rect.y)])
    pygame.draw.polygon(screen, PIG_COLOR, [(rect.x+rect.width, rect.y), (rect.x+rect.width-8, rect.y-12), (rect.x+rect.width-16, rect.y)])
    # Legs
    pygame.draw.rect(screen, (180,120,80), (rect.x+4, rect.y+rect.height-8, 8, 8))
    pygame.draw.rect(screen, (180,120,80), (rect.x+rect.width-12, rect.y+rect.height-8, 8, 8))

def draw_farmer(rect):
    # Farmer body
    pygame.draw.rect(screen, FARMER_COLOR, rect)
    # Head
    pygame.draw.ellipse(screen, (220,180,120), (rect.x+rect.width//4, rect.y-rect.height//2, rect.width//2, rect.height//2))
    # Hat
    pygame.draw.rect(screen, (120,80,0), (rect.x+rect.width//4, rect.y-rect.height//2-8, rect.width//2, 8))
    # Arms
    pygame.draw.rect(screen, FARMER_COLOR, (rect.x-8, rect.y+rect.height//4, 8, rect.height//4))
    pygame.draw.rect(screen, FARMER_COLOR, (rect.x+rect.width, rect.y+rect.height//4, 8, rect.height//4))

def draw_corn(rect):
    pygame.draw.ellipse(screen, CORN_COLOR, rect)
    pygame.draw.rect(screen, (80,180,40), (rect.x+rect.width//4, rect.y+rect.height//2, rect.width//2, 4))

def draw_sack(rect):
    pygame.draw.rect(screen, SACK_COLOR, rect)
    pygame.draw.line(screen, (120,80,0), (rect.x, rect.y), (rect.x+rect.width, rect.y), 2)

def main_menu():
    while True:
        screen.fill(BG_COLOR)
        title = font.render('Pig Corn Chase', True, (255,80,80))
        screen.blit(title, (WIDTH//2-title.get_width()//2, HEIGHT//3))
        msg = font.render('Eat 10 corn, avoid farmers! Arrow keys to move.', True, (0,0,0))
        screen.blit(msg, (WIDTH//2-msg.get_width()//2, HEIGHT//2))
        msg2 = font.render('Press SPACE to Start', True, (0,0,0))
        screen.blit(msg2, (WIDTH//2-msg2.get_width()//2, HEIGHT//2+40))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return

def game_loop():
    global pig, pig_vel, corn_eaten, corns, farmers, farmers_active, sacks
    pig = pygame.Rect(WIDTH//2, HEIGHT//2, CELL, CELL)
    pig_vel = [0, 0]
    corn_eaten = 0
    corns = [pygame.Rect(random.randint(0, WIDTH-CELL), random.randint(0, HEIGHT-CELL), CELL//2, CELL//2) for _ in range(5)]
    farmers = []
    farmers_active = False
    sacks = [pygame.Rect(random.randint(0, WIDTH-CELL), random.randint(0, HEIGHT-CELL), CELL, CELL//2) for _ in range(111)]
    last_farmer_spawn = 0
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    pig_vel[0] = -pig_speed
                elif event.key == pygame.K_RIGHT:
                    pig_vel[0] = pig_speed
                elif event.key == pygame.K_UP:
                    pig_vel[1] = -pig_speed
                elif event.key == pygame.K_DOWN:
                    pig_vel[1] = pig_speed
            elif event.type == pygame.KEYUP:
                if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    pig_vel[0] = 0
                elif event.key in (pygame.K_UP, pygame.K_DOWN):
                    pig_vel[1] = 0
        # Move pig
        pig.x += pig_vel[0]
        pig.y += pig_vel[1]
        pig.x = max(0, min(WIDTH-pig.width, pig.x))
        pig.y = max(0, min(HEIGHT-pig.height, pig.y))
        # Eat corn
        for corn in corns[:]:
            if pig.colliderect(corn):
                corns.remove(corn)
                corn_eaten += 1
        if len(corns) < 5:
            corns.append(pygame.Rect(random.randint(0, WIDTH-CELL), random.randint(0, HEIGHT-CELL), CELL//2, CELL//2))
        # Spawn 2 farmers every time pig reaches a new multiple of 10 corn
        if corn_eaten // 10 > last_farmer_spawn:
            for _ in range(2):
                while True:
                    fx = random.randint(0, WIDTH-CELL)
                    fy = random.randint(0, HEIGHT-CELL*2)
                    if abs(fx - pig.x) > 200 and abs(fy - pig.y) > 100:
                        farmers.append(pygame.Rect(fx, fy, CELL, CELL*2))
                        break
            farmers_active = True
            last_farmer_spawn = corn_eaten // 10
        # Move farmers
        if farmers_active:
            for farmer in farmers:
                # Move towards pig
                if pig.x < farmer.x:
                    farmer.x -= farmer_speed
                elif pig.x > farmer.x:
                    farmer.x += farmer_speed
                if pig.y < farmer.y:
                    farmer.y -= farmer_speed
                elif pig.y > farmer.y:
                    farmer.y += farmer_speed
                # Collide with pig (game over)
                if farmer.colliderect(pig):
                    msg = font.render('Caught! Press SPACE to restart.', True, (255,0,0))
                    screen.blit(msg, (WIDTH//2-msg.get_width()//2, HEIGHT//2))
                    pygame.display.flip()
                    pygame.time.wait(1000)
                    while True:
                        for event in pygame.event.get():
                            if event.type == pygame.QUIT:
                                pygame.quit()
                                sys.exit()
                            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                                return
                # Collide with hay sack
                for sack in sacks:
                    if farmer.colliderect(sack):
                        sacks.remove(sack)
                        farmers.remove(farmer)
                        break
        # Draw everything
        screen.fill(BG_COLOR)
        draw_pig(pig)
        for corn in corns:
            draw_corn(corn)
        for sack in sacks:
            draw_sack(sack)
        for farmer in farmers:
            draw_farmer(farmer)
        ui = font.render(f'Corn eaten: {corn_eaten}', True, (0,0,0))
        screen.blit(ui, (20,20))
        pygame.display.flip()
        clock.tick(30)

if __name__ == '__main__':
    while True:
        main_menu()
        game_loop()
