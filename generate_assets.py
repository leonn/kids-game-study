import pygame
import os

# --- Setup ---
pygame.init()
os.makedirs('assets', exist_ok=True)

PLAYER_SIZE = 80
PIXEL_SIZE = 40 # 40x40 internal resolution

TRANSFORMATIONS = [
    'Base', 'SSJ', 'SSJ2', 'SSJ3', 'SSJ4', 'God', 'Blue'
]

# Refined DBZ Palette
P = {
    'skin': (255, 219, 172), 'skin_s': (224, 172, 105),
    'orange': (255, 100, 0), 'orange_s': (180, 50, 0),
    'blue': (0, 80, 200), 'blue_s': (0, 40, 120),
    'white': (245, 245, 245), 'white_s': (180, 180, 190),
    'yellow_armor': (255, 230, 0), 'yellow_armor_s': (200, 180, 0),
    'purple': (120, 0, 180), 'purple_s': (80, 0, 120),
    'green': (0, 180, 0), 'green_s': (0, 120, 0),
    'pink': (255, 120, 200), 'pink_s': (220, 80, 160),
    'black': (20, 20, 25),
    'ssj_gold': (255, 255, 0), 'ssj_gold_s': (200, 180, 0),
    'ssj2_gold': (255, 255, 150),
    'ssj4_hair': (60, 0, 0),
    'god_red': (255, 30, 70),
    'blue_hair': (80, 200, 255),
    'aura_cyan': (0, 255, 255)
}

def get_hair_color(name, trans):
    if trans == 'Base': return P['black']
    if trans in ['SSJ', 'SSJ2', 'SSJ3']: return P['ssj_gold']
    if trans == 'SSJ4': return P['ssj4_hair']
    if trans == 'God': return P['god_red']
    if trans == 'Blue': return P['blue_hair']
    return P['black']

def draw_goku(surf, trans):
    h_c = get_hair_color('Goku', trans)
    h_s = (max(0, h_c[0]-50), max(0, h_c[1]-50), max(0, h_c[2]-50))
    
    # Accurate Hair Silhouette based on gokusample.png
    if trans == 'SSJ3':
        pygame.draw.polygon(surf, h_c, [(10,2), (30,2), (38,38), (20,40), (2,38)]) 
    else:
        # Complex polygon for iconic spiky hair
        points = [
            (20, 0), (28, 2), (35, 5), (32, 10), (38, 12), (34, 18), 
            (38, 22), (25, 22), (15, 22), (2, 22), (6, 18), (2, 12), 
            (8, 10), (5, 5), (12, 2)
        ]
        pygame.draw.polygon(surf, h_c, points)
        # Add a few internal spikes for depth
        pygame.draw.polygon(surf, h_s, [(18, 5), (22, 5), (20, 15)])

    # Face
    pygame.draw.rect(surf, P['skin'], (15, 12, 10, 10))
    pygame.draw.rect(surf, P['skin_s'], (15, 20, 10, 2))
    e_c = (0,0,0) if trans == 'Base' else P['aura_cyan']
    pygame.draw.rect(surf, (255,255,255), (17, 15, 2, 2))
    pygame.draw.rect(surf, (255,255,255), (21, 15, 2, 2))
    pygame.draw.rect(surf, e_c, (17, 15, 1, 1))
    pygame.draw.rect(surf, e_c, (21, 15, 1, 1))

    # Gi
    pygame.draw.rect(surf, P['orange'], (10, 22, 20, 14))
    pygame.draw.rect(surf, P['orange_s'], (10, 32, 20, 4))
    pygame.draw.polygon(surf, P['blue'], [(14, 22), (26, 22), (20, 28)]) # Undershirt
    pygame.draw.rect(surf, P['blue_s'], (10, 30, 20, 2)) # Belt

    # Arms/Boots
    pygame.draw.rect(surf, P['skin'], (6, 24, 4, 10))
    pygame.draw.rect(surf, P['skin'], (30, 24, 4, 10))
    pygame.draw.rect(surf, P['blue'], (6, 32, 4, 2)) # Wristbands
    pygame.draw.rect(surf, P['blue'], (30, 32, 4, 2))
    pygame.draw.rect(surf, P['blue_s'], (12, 36, 6, 4))
    pygame.draw.rect(surf, P['blue_s'], (22, 36, 6, 4))

def draw_vegeta(surf, trans):
    h_c = get_hair_color('Vegeta', trans)
    h_s = (max(0, h_c[0]-50), max(0, h_c[1]-50), max(0, h_c[2]-50))

    # Hair (Tall upward spikes)
    pygame.draw.rect(surf, h_c, (14, 0, 12, 16))
    for p in [(10,4,6,12), (24,4,6,12), (15,-2,10,6)]:
        pygame.draw.rect(surf, h_c, p)
    
    # Face
    pygame.draw.rect(surf, P['skin'], (15, 14, 10, 10))
    pygame.draw.polygon(surf, h_c, [(15,14), (25,14), (20,18)]) # Widow's peak
    e_c = (0,0,0) if trans == 'Base' else P['aura_cyan']
    pygame.draw.rect(surf, (255,255,255), (17, 17, 2, 2))
    pygame.draw.rect(surf, (255,255,255), (21, 17, 2, 2))

    # Armor
    pygame.draw.rect(surf, P['blue'], (10, 24, 20, 12))
    pygame.draw.rect(surf, P['white'], (12, 24, 16, 10)) # Chest plate
    pygame.draw.rect(surf, P['yellow_armor'], (14, 26, 12, 6)) # Rib detail
    
    # Gloves/Boots
    pygame.draw.rect(surf, P['white'], (5, 24, 5, 10))
    pygame.draw.rect(surf, P['white'], (30, 24, 5, 10))
    pygame.draw.rect(surf, P['white'], (12, 36, 6, 4))
    pygame.draw.rect(surf, P['white'], (22, 36, 6, 4))

def draw_vegito(surf, trans):
    h_c = get_hair_color('Vegito', trans)
    draw_goku(surf, trans)
    # Refined Vegito Colors
    pygame.draw.rect(surf, P['blue'], (10, 22, 20, 14))
    pygame.draw.rect(surf, P['blue_s'], (10, 32, 20, 4))
    pygame.draw.polygon(surf, P['orange'], [(14, 22), (26, 22), (20, 28)])
    # Potara
    pygame.draw.circle(surf, (255, 255, 0), (14, 20), 1)
    pygame.draw.circle(surf, (255, 255, 0), (26, 20), 1)
    # White Gloves/Boots
    for p in [(6, 24, 4, 10), (30, 24, 4, 10), (12, 36, 6, 4), (22, 36, 6, 4)]:
        pygame.draw.rect(surf, P['white'], p)

def draw_majin_buu(surf):
    # Head and tentacle
    pygame.draw.ellipse(surf, P['pink'], (15, 8, 10, 12)) # Face
    pygame.draw.polygon(surf, P['pink'], [(20,8), (28,2), (32,8), (20,12)]) # Tentacle
    # Body (Fat Buu)
    pygame.draw.ellipse(surf, P['pink'], (8, 18, 24, 20))
    pygame.draw.rect(surf, (40, 0, 40), (12, 20, 16, 12)) # Black vest
    pygame.draw.rect(surf, (255, 255, 0), (12, 20, 2, 12)) # Vest trim
    pygame.draw.rect(surf, (255, 255, 0), (26, 20, 2, 12))
    # Pants & Belt
    pygame.draw.rect(surf, P['white'], (10, 32, 20, 6))
    pygame.draw.rect(surf, (30, 30, 30), (10, 30, 20, 3)) # Black belt
    pygame.draw.rect(surf, (255, 255, 0), (18, 29, 4, 5)) # M symbol
    # Face
    pygame.draw.rect(surf, (0,0,0), (18, 14, 1, 1))
    pygame.draw.rect(surf, (0,0,0), (22, 14, 1, 1))

def draw_piccolo(surf):
    # Turban and Cape
    pygame.draw.rect(surf, P['white'], (10, 16, 20, 6)) # Cape top
    pygame.draw.rect(surf, P['white'], (13, 5, 14, 6)) # Turban
    # Face
    pygame.draw.rect(surf, P['green'], (15, 10, 10, 10))
    # Gi
    pygame.draw.rect(surf, P['purple'], (11, 22, 18, 14))
    pygame.draw.rect(surf, P['blue'], (11, 32, 18, 2)) # Belt
    # Arms
    pygame.draw.rect(surf, P['green'], (7, 22, 4, 10))
    pygame.draw.rect(surf, P['pink'], (8, 24, 2, 4))
    pygame.draw.rect(surf, P['green'], (29, 22, 4, 10))
    pygame.draw.rect(surf, P['pink'], (30, 24, 2, 4))

def draw_freeza(surf):
    # Head
    pygame.draw.ellipse(surf, P['white'], (16, 8, 8, 10))
    pygame.draw.ellipse(surf, P['purple'], (18, 8, 4, 3)) # Head gem
    # Body
    pygame.draw.ellipse(surf, P['white'], (12, 18, 16, 18))
    pygame.draw.ellipse(surf, P['purple'], (15, 22, 10, 8)) # Chest gem
    # Shoulders & Tail
    pygame.draw.circle(surf, P['purple'], (12, 20), 3)
    pygame.draw.circle(surf, P['purple'], (28, 20), 3)
    pygame.draw.polygon(surf, P['white'], [(28,30), (35,35), (32,38), (25,32)]) # Tail
    # Eyes
    pygame.draw.rect(surf, (200, 0, 0), (18, 12, 1, 1))
    pygame.draw.rect(surf, (200, 0, 0), (22, 12, 1, 1))

def draw_dabura(surf):
    # Horns & Head
    pygame.draw.rect(surf, (230, 230, 230), (14, 5, 2, 8))
    pygame.draw.rect(surf, (230, 230, 230), (24, 5, 2, 8))
    pygame.draw.rect(surf, (200, 0, 0), (15, 10, 10, 10))
    # Body & Cape
    pygame.draw.rect(surf, (200, 0, 0), (11, 20, 18, 15))
    pygame.draw.rect(surf, P['blue'], (8, 18, 24, 4)) # High collar cape
    pygame.draw.rect(surf, P['blue'], (8, 18, 4, 20)) # Cape sides
    pygame.draw.rect(surf, P['blue'], (28, 18, 4, 20))
    # Face
    pygame.draw.rect(surf, (0,0,0), (18, 14, 1, 1))
    pygame.draw.rect(surf, (0,0,0), (22, 14, 1, 1))

def save_sprites():
    chars = [
        ('Goku', draw_goku),
        ('Vegeta', draw_vegeta),
        ('Vegito', draw_vegito),
        ('Majin Buu', lambda s, t: draw_majin_buu(s)),
        ('Piccolo', lambda s, t: draw_piccolo(s)),
        ('Freeza', lambda s, t: draw_freeza(s)),
        ('Dabura', lambda s, t: draw_dabura(s))
    ]
    
    for name, draw_func in chars:
        for trans in TRANSFORMATIONS:
            if name not in ['Goku', 'Vegeta', 'Vegito'] and trans != 'Base':
                continue
                
            surf = pygame.Surface((40, 40), pygame.SRCALPHA)
            draw_func(surf, trans)
            
            # Scale up to 80x80
            final_surf = pygame.transform.scale(surf, (80, 80))
            filename = f"assets/{name.lower().replace(' ', '_')}_{trans.lower()}.png"
            pygame.image.save(final_surf, filename)
            print(f"Generated {filename}")

if __name__ == "__main__":
    save_sprites()
    pygame.quit()
