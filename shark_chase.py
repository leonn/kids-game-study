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
pygame.display.set_caption('Shark Chase')
clock = pygame.time.Clock()

# Colors
TUNA_COLOR = (80, 180, 255)
SHARK_BODY = (120, 120, 180)
SHARK_FIN = (80, 80, 120)
SHARK_EYE = (255,255,255)
SHARK_MOUTH = (255,0,0)
BG_COLOR = (40, 80, 180)

# Tuna
tuna = pygame.Rect(WIDTH//4, HEIGHT//2, CELL, CELL//2)
tuna_vel = [0, 0]
tuna_speed = 6

# Shark
shark_x = WIDTH-120
shark_y = HEIGHT//2
shark_speed = 2

font = pygame.font.SysFont(None, 32)

def draw_tuna(rect):
    # Body
    pygame.draw.ellipse(screen, TUNA_COLOR, rect)
    # Tail
    pygame.draw.polygon(screen, (40,120,255), [(rect.x, rect.y+rect.height//2), (rect.x-12, rect.y), (rect.x-12, rect.y+rect.height)])
    # Eye
    pygame.draw.circle(screen, (0,0,0), (rect.x+rect.width-8, rect.y+rect.height//3), 3)
    # Fins
    pygame.draw.polygon(screen, (120,220,255), [(rect.x+rect.width//2, rect.y), (rect.x+rect.width//2+8, rect.y-10), (rect.x+rect.width//2+16, rect.y)])
    pygame.draw.polygon(screen, (120,220,255), [(rect.x+rect.width//2, rect.y+rect.height), (rect.x+rect.width//2+8, rect.y+rect.height+10), (rect.x+rect.width//2+16, rect.y+rect.height)])

def draw_shark(x, y):
    # Body (torpedo shape)
    pygame.draw.ellipse(screen, SHARK_BODY, (x, y+8, CELL*2+16, CELL))
    # Tail (forked)
    pygame.draw.polygon(screen, SHARK_BODY, [
        (x-16, y+CELL//2+8),
        (x-32, y+8),
        (x-32, y+CELL+8)
    ])
    # Dorsal fin (top)
    pygame.draw.polygon(screen, SHARK_FIN, [
        (x+CELL, y+8),
        (x+CELL+12, y-16),
        (x+CELL+24, y+8)
    ])
    # Pectoral fins (sides)
    pygame.draw.polygon(screen, SHARK_FIN, [
        (x+CELL//2, y+CELL+8),
        (x+CELL//2+16, y+CELL+24),
        (x+CELL//2+32, y+CELL+8)
    ])
    pygame.draw.polygon(screen, SHARK_FIN, [
        (x+CELL//2, y+CELL+8),
        (x+CELL//2-16, y+CELL+24),
        (x+CELL//2-32, y+CELL+8)
    ])
    # Eyes
    pygame.draw.circle(screen, SHARK_EYE, (x+CELL*2+4, y+CELL//2+16), 8)
    pygame.draw.circle(screen, (0,0,0), (x+CELL*2+4, y+CELL//2+16), 4)
    # Mouth (curved, with teeth)
    pygame.draw.arc(screen, SHARK_MOUTH, (x+CELL*2-8, y+CELL//2+24, 32, 16), 3.14, 0, 3)
    # Teeth
    for i in range(5):
        pygame.draw.polygon(screen, (255,255,255), [
            (x+CELL*2-4+i*8, y+CELL//2+32),
            (x+CELL*2-2+i*8, y+CELL//2+40),
            (x+CELL*2+2+i*8, y+CELL//2+32)
        ])

def main_menu():
    while True:
        screen.fill(BG_COLOR)
        title = font.render('Shark Chase', True, (255,255,255))
        screen.blit(title, (WIDTH//2-title.get_width()//2, HEIGHT//3))
        msg = font.render('Move the tuna with arrow keys. Avoid the shark!', True, (255,255,255))
        screen.blit(msg, (WIDTH//2-msg.get_width()//2, HEIGHT//2))
        msg2 = font.render('Press SPACE to Start', True, (255,255,255))
        screen.blit(msg2, (WIDTH//2-msg2.get_width()//2, HEIGHT//2+40))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                return

def game_loop():
    global tuna, tuna_vel, shark_x, shark_y
    tuna = pygame.Rect(WIDTH//4, HEIGHT//2, CELL, CELL//2)
    tuna_vel = [0, 0]
    shark_x = WIDTH-120
    shark_y = HEIGHT//2
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    tuna_vel[0] = -tuna_speed
                elif event.key == pygame.K_RIGHT:
                    tuna_vel[0] = tuna_speed
                elif event.key == pygame.K_UP:
                    tuna_vel[1] = -tuna_speed
                elif event.key == pygame.K_DOWN:
                    tuna_vel[1] = tuna_speed
            elif event.type == pygame.KEYUP:
                if event.key in (pygame.K_LEFT, pygame.K_RIGHT):
                    tuna_vel[0] = 0
                elif event.key in (pygame.K_UP, pygame.K_DOWN):
                    tuna_vel[1] = 0
        # Move tuna
        tuna.x += tuna_vel[0]
        tuna.y += tuna_vel[1]
        tuna.x = max(0, min(WIDTH-tuna.width, tuna.x))
        tuna.y = max(0, min(HEIGHT-tuna.height, tuna.y))
        # Move shark towards tuna
        if tuna.x < shark_x:
            shark_x -= shark_speed
        elif tuna.x > shark_x:
            shark_x += shark_speed
        if tuna.y < shark_y:
            shark_y -= shark_speed
        elif tuna.y > shark_y:
            shark_y += shark_speed
        # Collision: shark eats tuna
        shark_rect = pygame.Rect(shark_x, shark_y, CELL*2, CELL)
        if shark_rect.colliderect(tuna):
            msg = font.render('Shark ate the tuna! Press SPACE for menu.', True, (255,0,0))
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
        # Draw everything
        screen.fill(BG_COLOR)
        draw_tuna(tuna)
        draw_shark(shark_x, shark_y)
        pygame.display.flip()
        clock.tick(30)

if __name__ == '__main__':
    while True:
        main_menu()
        game_loop()
