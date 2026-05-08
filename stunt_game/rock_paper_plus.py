# Rock, Paper, Scissors, Rope, Fire, Water, Thunder - All-in-one Game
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

WIDTH, HEIGHT = 600, 520  # Increased height for better readability
CHOICES = [
    {"name": "Rock", "color": (120, 120, 120)},
    {"name": "Paper", "color": (220, 220, 180)},
    {"name": "Scissors", "color": (180, 180, 220)},
    {"name": "Rope", "color": (180, 140, 80)},
    {"name": "Fire", "color": (255, 80, 20)},
    {"name": "Water", "color": (40, 120, 255)},
    {"name": "Thunder", "color": (255, 255, 80)}
]
# Win matrix: row beats col (1), loses (-1), tie (0)
# Updated for more common sense logic
WIN_MATRIX = [
    # R  P  S  Ro F  W  T
    [ 0,-1, 1, 1,-1,-1,-1], # Rock
    [ 1, 0,-1,-1,-1,-1, 1], # Paper (Paper loses to Fire, Water, Rope)
    [-1, 1, 0, 1,-1,-1,-1], # Scissors
    [-1, 1,-1, 0, 1, 1,-1], # Rope
    [ 1, 1, 1,-1, 0,-1, 1], # Fire (Fire beats Paper, Scissors, Rock, Thunder)
    [ 1, 1, 1,-1, 1, 0,-1], # Water (Water beats Fire, Rock, Scissors)
    [ 1,-1, 1, 1,-1, 1, 0]  # Thunder
]

ICONS = {}
def draw_icon(name, color, surf, x, y, size):
    # Draws a simple icon for each choice
    cx, cy = x+size//2, y+size//2
    if name == "Rock":
        pygame.draw.circle(surf, color, (cx, cy), size//3)
        pygame.draw.circle(surf, (80,80,80), (cx, cy), size//3, 3)
    elif name == "Paper":
        pygame.draw.rect(surf, color, (x+size//4, y+size//4, size//2, size//2))
        pygame.draw.rect(surf, (180,180,180), (x+size//4, y+size//4, size//2, size//2), 2)
    elif name == "Scissors":
        pygame.draw.line(surf, color, (cx-8, cy-8), (cx+8, cy+8), 5)
        pygame.draw.line(surf, color, (cx+8, cy-8), (cx-8, cy+8), 5)
        pygame.draw.circle(surf, (80,80,80), (cx-5, cy+5), 4, 2)
        pygame.draw.circle(surf, (80,80,80), (cx+5, cy-5), 4, 2)
    elif name == "Rope":
        pygame.draw.arc(surf, color, (x+8, y+8, size-16, size-16), 0, 3.14, 5)
        pygame.draw.arc(surf, (120,80,40), (x+8, y+8, size-16, size-16), 3.14, 6.28, 2)
    elif name == "Fire":
        pygame.draw.polygon(surf, color, [(cx, y+8), (x+size-8, cy), (cx, y+size-8), (x+8, cy)])
        pygame.draw.polygon(surf, (255,180,80), [(cx, y+18), (x+size-18, cy), (cx, y+size-18), (x+18, cy)])
    elif name == "Water":
        pygame.draw.ellipse(surf, color, (x+8, y+8, size-16, size-16))
        pygame.draw.ellipse(surf, (80,180,255), (x+12, y+12, size-24, size-24))
    elif name == "Thunder":
        pygame.draw.polygon(surf, color, [(cx, y+8), (cx+8, cy), (cx-2, cy), (cx+2, y+size-8), (cx-8, cy), (cx+2, cy)])
        pygame.draw.lines(surf, (255,255,255), False, [(cx, y+8), (cx+8, cy), (cx-2, cy), (cx+2, y+size-8)], 2)

def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("Rock Paper Scissors +")
    font = pygame.font.SysFont(None, 36)
    small_font = pygame.font.SysFont(None, 24)
    player_score = 0
    ai_score = 0
    round_result = None
    player_choice = None
    ai_choice = None
    running = True
    while running:
        screen.fill((30, 30, 40))
        title = font.render("Rock Paper Scissors +", True, (255,255,0))
        screen.blit(title, (WIDTH//2 - title.get_width()//2, 20))
        # Draw choices
        for i, c in enumerate(CHOICES):
            bx = 40 + i*80
            by = HEIGHT-140
            pygame.draw.rect(screen, c["color"], (bx, by, 64, 64), 0 if player_choice==i else 2)
            draw_icon(c["name"], c["color"], screen, bx, by, 64)
            label = small_font.render(c["name"], True, (0,0,0))
            screen.blit(label, (bx+32-label.get_width()//2, by+70))
        # Draw scores
        pscore = font.render(f"You: {player_score}", True, (255,255,255))
        aiscore = font.render(f"AI: {ai_score}", True, (255,255,255))
        screen.blit(pscore, (40, 60))
        screen.blit(aiscore, (WIDTH-aiscore.get_width()-40, 60))
        # Draw last round
        if player_choice is not None and ai_choice is not None:
            px, py = WIDTH//2-120, 150
            ax, ay = WIDTH//2+56, 150
            draw_icon(CHOICES[player_choice]["name"], CHOICES[player_choice]["color"], screen, px, py, 64)
            draw_icon(CHOICES[ai_choice]["name"], CHOICES[ai_choice]["color"], screen, ax, ay, 64)
            vs = font.render("VS", True, (255,255,255))
            screen.blit(vs, (WIDTH//2-vs.get_width()//2, py+20))
            if round_result == 1:
                res = "You Win!"
                color = (0,255,0)
            elif round_result == -1:
                res = "AI Wins!"
                color = (255,0,0)
            else:
                res = "Draw!"
                color = (255,255,0)
            res_text = font.render(res, True, color)
            screen.blit(res_text, (WIDTH//2-res_text.get_width()//2, py+80))
        # Instructions
        instr = small_font.render("Press 1-7 to choose. ESC to quit.", True, (200,200,200))
        screen.blit(instr, (WIDTH//2-instr.get_width()//2, HEIGHT-50))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                for i in range(7):
                    if event.key == getattr(pygame, f'K_{i+1}'):
                        player_choice = i
                        ai_choice = random.randint(0,6)
                        round_result = WIN_MATRIX[player_choice][ai_choice]
                        if round_result == 1:
                            player_score += 1
                        elif round_result == -1:
                            ai_score += 1
                        break
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
