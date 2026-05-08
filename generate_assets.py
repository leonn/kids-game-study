import pygame
import os

# --- Setup ---
pygame.init()
os.makedirs('assets', exist_ok=True)

PLAYER_SIZE = 80
PIXEL_SIZE = 40 # 40x40 internal resolution

TRANSFORMATIONS = [
    'Base', 'SSJ', 'SSJ2', 'SSJ3', 'SSJ4', 'God', 'Blue', 'Rose', 'SSJ3 Rose', 'Ultimate', 'Beast', 'Golden', 'Black', 'Super Baby 1', 'Super Baby 2', 'Golden Ape', 'Legendary Bizzar Mode'
]

# High Detail DBZ Palette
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
    'rose_hair': (255, 100, 255),
    'beast_hair': (220, 220, 235),
    'aura_cyan': (0, 255, 255),
    'grey': (100, 100, 100),
    'dark_grey': (50, 50, 50)
}

def get_hair_color(name, trans):
    if trans == 'Base' or trans == 'Ultimate': return P['black']
    if trans in ['SSJ', 'SSJ2', 'SSJ3']: return P['ssj_gold']
    if trans == 'SSJ4': return P['ssj4_hair']
    if trans == 'God': return P['god_red']
    if trans == 'Blue': return P['blue_hair']
    if trans == 'Rose': return P['rose_hair']
    if trans == 'Beast': return P['beast_hair']
    return P['black']

def draw_detailed_goku_body(surf, state, frame, clothing=P['orange'], clothing_s=P['orange_s'], undershirt=P['blue'], belt=P['blue_s']):
    breathe = 1 if (state == 'idle' and frame == 1) else 0
    
    # Torso
    pygame.draw.rect(surf, clothing, (10, 22 + breathe, 20, 14 - breathe))
    pygame.draw.rect(surf, clothing_s, (10, 32, 20, 4))
    pygame.draw.polygon(surf, undershirt, [(14, 22 + breathe), (26, 22 + breathe), (20, 28 + breathe)]) 
    pygame.draw.rect(surf, belt, (10, 30 + breathe, 20, 2)) # Belt

    # Arms
    if state == 'attack':
        pygame.draw.rect(surf, P['skin'], (25, 24, 15, 6)) # Punching arm
        pygame.draw.rect(surf, undershirt, (35, 24, 3, 6)) # Wristband on punching arm
        pygame.draw.rect(surf, P['skin'], (6, 24, 4, 10))
    elif state == 'defense':
        pygame.draw.rect(surf, P['skin'], (12, 18, 6, 12))
        pygame.draw.rect(surf, P['skin'], (22, 18, 6, 12))
        pygame.draw.rect(surf, undershirt, (12, 26, 6, 3)) # Wristbands
        pygame.draw.rect(surf, undershirt, (22, 26, 6, 3))
    else:
        pygame.draw.rect(surf, P['skin'], (6, 24 + breathe, 4, 10))
        pygame.draw.rect(surf, P['skin'], (30, 24 + breathe, 4, 10))
        pygame.draw.rect(surf, undershirt, (6, 32 + breathe, 4, 2)) # Wristbands
        pygame.draw.rect(surf, undershirt, (30, 32 + breathe, 4, 2))

    # Legs
    pygame.draw.rect(surf, P['blue_s'], (12, 36, 6, 4))
    pygame.draw.rect(surf, P['blue_s'], (22, 36, 6, 4))

def draw_detailed_face(surf, off_y, trans, state):
    pygame.draw.rect(surf, P['skin'], (15, 12 + off_y, 10, 10))
    pygame.draw.rect(surf, P['skin_s'], (15, 20 + off_y, 10, 2)) # Face shading
    
    if state == 'damage':
        pygame.draw.line(surf, (0,0,0), (17, 15+off_y), (19, 17+off_y), 1)
        pygame.draw.line(surf, (0,0,0), (21, 15+off_y), (23, 17+off_y), 1)
    else:
        e_c = (0,0,0) if trans in ['Base', 'Ultimate'] else P['aura_cyan']
        if trans == 'Rose': e_c = (150, 0, 150)
        if trans == 'Beast': e_c = (200, 0, 0)
        pygame.draw.rect(surf, (255,255,255), (17, 15+off_y, 2, 2))
        pygame.draw.rect(surf, (255,255,255), (21, 15+off_y, 2, 2))
        pygame.draw.rect(surf, e_c, (17, 15+off_y, 1, 1))
        pygame.draw.rect(surf, e_c, (21, 15+off_y, 1, 1))

def draw_ssj4_tail(surf, state, frame, off_y):
    tail_red = (160, 20, 20)
    breathe = 1 if (state == 'idle' and frame == 1) else 0
    tx, ty = 10, 32 + breathe + off_y
    if state == 'attack':
        pts = [(tx, ty), (tx-4, ty+2), (tx-10, ty), (tx-8, ty-6), (tx-4, ty-4)]
    else:
        s = 2 if frame == 1 else 0
        pts = [(tx, ty), (tx-6, ty+4+s), (tx-12, ty+2+s), (tx-10, ty-4+s), (tx-6, ty-2+s)]
    pygame.draw.polygon(surf, tail_red, pts)

def draw_goku(surf, trans, state, frame):
    h_c = get_hair_color('Goku', trans)
    h_s = (max(0, h_c[0]-50), max(0, h_c[1]-50), max(0, h_c[2]-50))
    
    off_y = 1 if (state == 'idle' and frame == 1) else 0
    if state == 'damage': off_y = -2

    if trans == 'SSJ4':
        draw_ssj4_tail(surf, state, frame, off_y)

    # Hair
    if trans == 'SSJ3':
        pygame.draw.polygon(surf, h_c, [(10,2+off_y), (30,2+off_y), (38,38+off_y), (20,40+off_y), (2,38+off_y)]) 
    elif trans in ['SSJ', 'SSJ2', 'Blue']:
        points = [(20, 18+off_y), (12, 12+off_y), (8, 0+off_y), (14, 5+off_y), (18, -2+off_y), (22, 5+off_y), (28, 0+off_y), (32, 12+off_y), (25, 18+off_y)]
        pygame.draw.polygon(surf, h_c, points)
        if trans == 'SSJ2':
            pygame.draw.polygon(surf, h_c, [(10, 8+off_y), (5, 4+off_y), (12, 12+off_y)])
            pygame.draw.polygon(surf, h_c, [(30, 8+off_y), (35, 4+off_y), (28, 12+off_y)])
    else:
        points = [(20, 0+off_y), (28, 2+off_y), (35, 5+off_y), (32, 10+off_y), (38, 12+off_y), (34, 18+off_y), (38, 22+off_y), (25, 22+off_y), (15, 22+off_y), (2, 22+off_y), (6, 18+off_y), (2, 12+off_y), (8, 10+off_y), (5, 5+off_y), (12, 2+off_y)]
        pygame.draw.polygon(surf, h_c, points)
        pygame.draw.polygon(surf, h_s, [(18, 5+off_y), (22, 5+off_y), (20, 15+off_y)]) # Detail

    draw_detailed_face(surf, off_y, trans, state)
    if trans == 'SSJ4':
        draw_detailed_goku_body(surf, state, frame, clothing=(180, 20, 20), clothing_s=(140, 0, 0), undershirt=P['skin'], belt=(200, 180, 0))
    else:
        draw_detailed_goku_body(surf, state, frame)

def draw_vegeta(surf, trans, state, frame):
    h_c = get_hair_color('Vegeta', trans)
    off_y = 1 if (state == 'idle' and frame == 1) else 0
    if state == 'damage': off_y = -2

    if trans == 'SSJ4':
        draw_ssj4_tail(surf, state, frame, off_y)

    # Hair
    if trans == 'Base':
        pygame.draw.rect(surf, h_c, (14, 0+off_y, 12, 16))
        for p in [(10,4+off_y,6,12), (24,4+off_y,6,12), (15,-2+off_y,10,6)]:
            pygame.draw.rect(surf, h_c, p)
    else:
        points = [(20, 18+off_y), (10, 10+off_y), (6, -4+off_y), (14, 2+off_y), (20, -6+off_y), (26, 2+off_y), (34, -4+off_y), (30, 10+off_y)]
        pygame.draw.polygon(surf, h_c, points)

    # Face
    pygame.draw.rect(surf, P['skin'], (15, 14+off_y, 10, 10))
    pygame.draw.polygon(surf, h_c, [(15,14+off_y), (25,14+off_y), (20,18+off_y)]) # Widow's peak
    
    # Body (Armor or Fur for SSJ4)
    breathe = 1 if (state == 'idle' and frame == 1) else 0
    if trans == 'SSJ4':
        pygame.draw.rect(surf, (180, 20, 20), (10, 24 + breathe, 20, 12 - breathe))
        pygame.draw.polygon(surf, P['skin'], [(14, 24+breathe), (26, 24+breathe), (20, 30+breathe)])
    else:
        pygame.draw.rect(surf, P['blue'], (10, 24 + breathe, 20, 12 - breathe))
        pygame.draw.rect(surf, P['white'], (12, 24 + breathe, 16, 10 - breathe)) # Chest plate
        pygame.draw.rect(surf, P['yellow_armor'], (14, 26 + breathe, 12, 6 - breathe)) # Ribs
    
    if state == 'attack':
        pygame.draw.rect(surf, P['white'], (25, 24, 15, 6)) # Glove
    elif state == 'defense':
        pygame.draw.rect(surf, P['white'], (12, 16, 6, 12))
        pygame.draw.rect(surf, P['white'], (22, 16, 6, 12))
    else:
        pygame.draw.rect(surf, P['white'], (5, 24 + breathe, 5, 10))
        pygame.draw.rect(surf, P['white'], (30, 24 + breathe, 5, 10))
    
    b_c = P['white'] if trans != 'SSJ4' else (40, 40, 120)
    pygame.draw.rect(surf, b_c, (12, 36, 6, 4))
    pygame.draw.rect(surf, b_c, (22, 36, 6, 4))

def draw_vegito(surf, trans, state, frame):
    draw_goku(surf, trans, state, frame)
    off_y = 1 if (state == 'idle' and frame == 1) else 0
    # Potara
    pygame.draw.circle(surf, (255, 255, 0), (14, 20+off_y), 1)
    pygame.draw.circle(surf, (255, 255, 0), (26, 20+off_y), 1)
    # Vegito Colors (Blue Gi, Orange undershirt)
    draw_detailed_goku_body(surf, state, frame, clothing=P['blue'], clothing_s=P['blue_s'], undershirt=P['orange'], belt=P['blue_s'])
    # White gloves/boots
    if state != 'attack' and state != 'defense':
        pygame.draw.rect(surf, P['white'], (6, 24 + (1 if (state == 'idle' and frame == 1) else 0), 4, 10))
        pygame.draw.rect(surf, P['white'], (30, 24 + (1 if (state == 'idle' and frame == 1) else 0), 4, 10))

def draw_goku_black(surf, trans, state, frame):
    h_c = get_hair_color('Goku Black', trans)
    off_y = 1 if (state == 'idle' and frame == 1) else 0
    if state == 'damage': off_y = -2

    # Hair
    points = [(20, 0+off_y), (28, 2+off_y), (35, 5+off_y), (32, 10+off_y), (38, 12+off_y), (34, 18+off_y), (38, 22+off_y), (25, 22+off_y), (15, 22+off_y), (2, 22+off_y), (6, 18+off_y), (2, 12+off_y), (8, 10+off_y), (5, 5+off_y), (12, 2+off_y)]
    pygame.draw.polygon(surf, h_c, points)
    
    draw_detailed_face(surf, off_y, trans, state)
    pygame.draw.circle(surf, (150, 255, 0), (14, 18+off_y), 1) # Potara
    
    # Body (Grey/Black)
    draw_detailed_goku_body(surf, state, frame, clothing=P['dark_grey'], clothing_s=P['black'], undershirt=(150, 0, 0), belt=(150,0,0))
    # White boots
    pygame.draw.rect(surf, P['white'], (12, 36, 6, 4))
    pygame.draw.rect(surf, P['white'], (22, 36, 6, 4))

def draw_gohan(surf, trans, state, frame):
    h_c = get_hair_color('Gohan', trans)
    off_y = 1 if (state == 'idle' and frame == 1) else 0
    if state == 'damage': off_y = -2

    # Hair
    if trans == 'Beast':
        # Massive tall hair
        points = [
            (20, 18+off_y), (8, 5+off_y), (4, -15+off_y), (14, -5+off_y), 
            (20, -20+off_y), (26, -5+off_y), (36, -15+off_y), (32, 5+off_y)
        ]
        pygame.draw.polygon(surf, h_c, points)
    elif trans in ['SSJ', 'SSJ2', 'Ultimate']:
        points = [(20, 18+off_y), (12, 10+off_y), (10, -2+off_y), (16, 5+off_y), (20, -4+off_y), (24, 5+off_y), (30, -2+off_y), (28, 10+off_y)]
        pygame.draw.polygon(surf, h_c, points)
        if trans == 'SSJ2':
            pygame.draw.polygon(surf, h_c, [(10, 5+off_y), (5, 0+off_y), (15, 10+off_y)])
    else: # Base
        points = [(20, 18+off_y), (12, 15+off_y), (8, 5+off_y), (15, 12+off_y), (20, 0+off_y), (25, 12+off_y), (32, 5+off_y), (28, 15+off_y)]
        pygame.draw.polygon(surf, h_c, points)

    draw_detailed_face(surf, off_y, trans, state)

    # Body (Purple Gi)
    draw_detailed_goku_body(surf, state, frame, clothing=P['purple'], clothing_s=P['purple_s'], undershirt=P['blue'], belt=P['blue_s'])

def draw_gogeta(surf, trans, state, frame):
    h_c = get_hair_color('Goku', trans)
    if trans == 'SSJ4':
        h_c = (180, 40, 0) # Darker but distinct red for SSJ4 Gogeta
    
    off_y = 1 if (state == 'idle' and frame == 1) else 0
    if state == 'damage': off_y = -2

    if trans == 'SSJ4':
        draw_ssj4_tail(surf, state, frame, off_y)

    # Hair
    if trans == 'SSJ3':
        pygame.draw.polygon(surf, h_c, [(10,2+off_y), (30,2+off_y), (38,38+off_y), (20,40+off_y), (2,38+off_y)]) 
    elif trans in ['SSJ', 'SSJ2', 'Blue']:
        points = [(20, 18+off_y), (12, 12+off_y), (8, 0+off_y), (14, 5+off_y), (18, -2+off_y), (22, 5+off_y), (28, 0+off_y), (32, 12+off_y), (25, 18+off_y)]
        pygame.draw.polygon(surf, h_c, points)
    elif trans == 'SSJ4':
        # SSJ4 Hair (same shape as Goku's)
        points = [(20, 0+off_y), (28, 2+off_y), (35, 5+off_y), (32, 10+off_y), (38, 12+off_y), (34, 18+off_y), (38, 22+off_y), (25, 22+off_y), (15, 22+off_y), (2, 22+off_y), (6, 18+off_y), (2, 12+off_y), (8, 10+off_y), (5, 5+off_y), (12, 2+off_y)]
        pygame.draw.polygon(surf, h_c, points)
        h_s = (max(0, h_c[0]-40), max(0, h_c[1]-40), max(0, h_c[2]-40))
        pygame.draw.polygon(surf, h_s, [(18, 5+off_y), (22, 5+off_y), (20, 15+off_y)]) # Detail
    else:
        points = [(20, 0+off_y), (28, 2+off_y), (35, 5+off_y), (32, 10+off_y), (38, 12+off_y), (34, 18+off_y), (38, 22+off_y), (25, 22+off_y), (15, 22+off_y), (2, 22+off_y), (6, 18+off_y), (2, 12+off_y), (8, 10+off_y), (5, 5+off_y), (12, 2+off_y)]
        pygame.draw.polygon(surf, h_c, points)

    draw_detailed_face(surf, off_y, trans, state)
    
    # Body (Metamoran Vest)
    breathe = 1 if (state == 'idle' and frame == 1) else 0
    if trans == 'SSJ4':
        # SSJ4 Gogeta has red fur body
        draw_detailed_goku_body(surf, state, frame, clothing=(180, 20, 20), clothing_s=(140, 0, 0), undershirt=P['skin'], belt=(50, 150, 255))
    else:
        # Standard skin body
        draw_detailed_goku_body(surf, state, frame, clothing=P['white'], clothing_s=P['white_s'], undershirt=P['skin'], belt=P['blue'])
    
    # Draw Metamoran Vest on top
    vest_color = (30, 30, 30)
    padding_color = (255, 150, 0)
    if trans == 'SSJ4':
        # SSJ4 Gogeta vest padding is usually teal/blue or darker orange
        padding_color = (200, 100, 0) 
        
    pygame.draw.rect(surf, vest_color, (10, 22 + breathe, 20, 10)) # Vest main
    pygame.draw.rect(surf, padding_color, (10, 22 + breathe, 4, 10)) # Padding left
    pygame.draw.rect(surf, padding_color, (26, 22 + breathe, 4, 10)) # Padding right
    pygame.draw.rect(surf, padding_color, (10, 22 + breathe, 20, 3)) # Padding top

def draw_majin_buu(surf, trans, state, frame):
    off_y = 1 if (state == 'idle' and frame == 1) else 0
    if state == 'damage': off_y = -2
    breathe = 1 if (state == 'idle' and frame == 1) else 0

    # Head and tentacle
    pygame.draw.ellipse(surf, P['pink'], (15, 8+off_y, 10, 12)) 
    pygame.draw.polygon(surf, P['pink'], [(20,8+off_y), (28,2+off_y), (32,8+off_y), (20,12+off_y)]) 
    
    # Body (Fat Buu)
    pygame.draw.ellipse(surf, P['pink'], (8, 18+breathe, 24, 20-breathe))
    pygame.draw.rect(surf, (40, 0, 40), (12, 20+breathe, 16, 12-breathe)) # Black vest
    pygame.draw.rect(surf, (255, 255, 0), (12, 20+breathe, 2, 12-breathe)) # Vest trim
    pygame.draw.rect(surf, (255, 255, 0), (26, 20+breathe, 2, 12-breathe))
    
    # Arms
    if state == 'attack':
        pygame.draw.rect(surf, P['pink'], (28, 22, 12, 8))
    elif state == 'defense':
        pygame.draw.rect(surf, P['pink'], (12, 18, 16, 10))
    else:
        pygame.draw.rect(surf, P['pink'], (4, 22+breathe, 6, 12))
        pygame.draw.rect(surf, P['pink'], (30, 22+breathe, 6, 12))

    # Pants & Belt
    pygame.draw.rect(surf, P['white'], (10, 32, 20, 6))
    pygame.draw.rect(surf, (30, 30, 30), (10, 30, 20, 3)) 
    pygame.draw.rect(surf, (255, 255, 0), (18, 29, 4, 5)) 
    
    # Face
    if state == 'damage':
        pygame.draw.line(surf, (0,0,0), (18, 14+off_y), (22, 14+off_y))
    else:
        pygame.draw.rect(surf, (0,0,0), (18, 14+off_y, 1, 1))
        pygame.draw.rect(surf, (0,0,0), (22, 14+off_y, 1, 1))

def draw_piccolo(surf, trans, state, frame):
    off_y = 1 if (state == 'idle' and frame == 1) else 0
    if state == 'damage': off_y = -2
    breathe = 1 if (state == 'idle' and frame == 1) else 0

    # Turban and Cape
    pygame.draw.rect(surf, P['white'], (10, 16+breathe, 20, 6)) # Cape top
    pygame.draw.rect(surf, P['white'], (13, 5+off_y, 14, 6)) # Turban
    # Face
    pygame.draw.rect(surf, P['green'], (15, 10+off_y, 10, 10))
    # Gi
    pygame.draw.rect(surf, P['purple'], (11, 22+breathe, 18, 14-breathe))
    pygame.draw.rect(surf, P['blue'], (11, 32, 18, 2)) 
    
    # Arms
    if state == 'attack':
        pygame.draw.rect(surf, P['green'], (28, 22, 12, 6))
    elif state == 'defense':
        pygame.draw.rect(surf, P['white'], (8, 18, 24, 18))
    else:
        pygame.draw.rect(surf, P['green'], (7, 22+breathe, 4, 10))
        pygame.draw.rect(surf, P['pink'], (8, 24+breathe, 2, 4)) # Muscle
        pygame.draw.rect(surf, P['green'], (29, 22+breathe, 4, 10))
        pygame.draw.rect(surf, P['pink'], (30, 24+breathe, 2, 4))

def draw_freeza(surf, trans, state, frame):
    off_y = 1 if (state == 'idle' and frame == 1) else 0
    if state == 'damage': off_y = -2
    breathe = 1 if (state == 'idle' and frame == 1) else 0

    # Transformation colors
    skin = P['white']
    skin_s = P['white_s']
    gem = P['purple']
    
    if trans == 'Golden':
        skin = (255, 215, 0) # Golden
        skin_s = (200, 160, 0) # Gold shadow
        gem = (150, 0, 180) # Purple gems
    elif trans == 'Black':
        skin = (30, 30, 30) # Black
        skin_s = (10, 10, 10) # Dark shadow
        gem = (180, 0, 255) # Bright purple gems

    # Head
    pygame.draw.ellipse(surf, skin, (16, 8+off_y, 8, 10))
    pygame.draw.ellipse(surf, gem, (18, 8+off_y, 4, 3)) # Head gem
    # Body
    pygame.draw.ellipse(surf, skin, (12, 18+breathe, 16, 18-breathe))
    pygame.draw.ellipse(surf, gem, (15, 22+breathe, 10, 8-breathe)) # Chest gem
    
    # Arms/Tail
    if state == 'attack':
        pygame.draw.rect(surf, skin, (28, 22, 10, 5))
    elif state == 'defense':
        pygame.draw.rect(surf, skin, (10, 16, 6, 12))
        pygame.draw.rect(surf, skin, (24, 16, 6, 12))
    else:
        pygame.draw.circle(surf, gem, (12, 20+breathe), 3)
        pygame.draw.circle(surf, gem, (28, 20+breathe), 3)
    
    pygame.draw.polygon(surf, skin, [(28,30), (35,35), (32,38), (25,32)]) # Tail
    
    # Eyes
    e_c = (200, 0, 0) if state != 'damage' else (0,0,0)
    pygame.draw.rect(surf, e_c, (18, 12+off_y, 1, 1))
    pygame.draw.rect(surf, e_c, (22, 12+off_y, 1, 1))

def draw_golden_ape(surf, state, frame):
    off_y = 1 if (state == 'idle' and frame == 1) else 0
    if state == 'damage': off_y = -2
    breathe = 1 if (state == 'idle' and frame == 1) else 0
    
    g1, g2 = (255, 215, 0), (200, 160, 0) # Gold / Fur colors
    
    # Body (Massive and bulky - using more of the 40x40 space)
    pygame.draw.ellipse(surf, g1, (4, 8+breathe, 32, 30-breathe))
    # Chest detail (Pecs)
    pygame.draw.ellipse(surf, g2, (10, 14+breathe, 10, 12))
    pygame.draw.ellipse(surf, g2, (20, 14+breathe, 10, 12))
    
    # Massive Arms
    if state == 'attack':
        # Massive arm lunging forward
        pygame.draw.rect(surf, g1, (25, 10+off_y, 14, 10))
        pygame.draw.rect(surf, g1, (4, 12+breathe, 8, 20))
    elif state == 'defense':
        # Crossed massive arms
        pygame.draw.rect(surf, g1, (8, 12, 10, 18))
        pygame.draw.rect(surf, g1, (22, 12, 10, 18))
    else:
        # Relaxed bulky arms
        pygame.draw.rect(surf, g1, (1, 12+breathe, 9, 20))
        pygame.draw.rect(surf, g1, (30, 12+breathe, 9, 20))
        
    # Legs (Short, thick, powerful)
    pygame.draw.rect(surf, g2, (8, 34, 10, 6))
    pygame.draw.rect(surf, g2, (22, 34, 10, 6))
    
    # Head (Great Ape features)
    pygame.draw.circle(surf, g1, (20, 8+off_y), 10) # Main head
    pygame.draw.rect(surf, g1, (14, 10+off_y, 12, 8)) # Large snout/muzzle
    
    # Red Glowing Eyes
    if state != 'damage':
        pygame.draw.rect(surf, (255, 0, 0), (16, 6+off_y, 3, 2))
        pygame.draw.rect(surf, (255, 0, 0), (21, 6+off_y, 3, 2))
    else:
        # Blank eyes for damage
        pygame.draw.rect(surf, (50, 0, 0), (16, 6+off_y, 3, 2))
        pygame.draw.rect(surf, (50, 0, 0), (21, 6+off_y, 3, 2))

    # Tail (Thick golden fur)
    pygame.draw.polygon(surf, g1, [(4, 25), (0, 15), (2, 35)])

def draw_baby(surf, trans, state, frame):
    if trans == 'Golden Ape':
        draw_golden_ape(surf, state, frame)
        return

    off_y = 1 if (state == 'idle' and frame == 1) else 0
    if state == 'damage': off_y = -2
    breathe = 1 if (state == 'idle' and frame == 1) else 0

    # Baby Vegeta features
    h_c = (220, 220, 220) # White/Silver hair
    
    # Hair / Head
    if trans == 'Base':
        pygame.draw.rect(surf, h_c, (14, 2+off_y, 12, 14))
    elif trans == 'Super Baby 1' or trans == 'Super Baby 2':
        points = [(20, 18+off_y), (10, 5+off_y), (15, -5+off_y), (20, -10+off_y), (25, -5+off_y), (30, 5+off_y)]
        pygame.draw.polygon(surf, h_c, points)
    
    # Face Lines (Baby's signature)
    pygame.draw.rect(surf, P['skin'], (15, 12+off_y, 10, 10))
    pygame.draw.line(surf, (200, 0, 0), (15, 12+off_y), (15, 22+off_y), 1)
    pygame.draw.line(surf, (200, 0, 0), (24, 12+off_y), (24, 22+off_y), 1) # Red line
    
    # Body (GT Armor)
    c1, c2 = (40, 40, 60), (200, 180, 0)
    draw_detailed_goku_body(surf, state, frame, clothing=c1, clothing_s=(20, 20, 40), undershirt=(220, 220, 220), belt=c2)
    
    if trans in ['Super Baby 1', 'Super Baby 2']:
        pygame.draw.rect(surf, c2, (8, 20+breathe, 6, 4))
        pygame.draw.rect(surf, c2, (26, 20+breathe, 6, 4))

def draw_broly(surf, trans, state, frame):
    off_y = 1 if (state == 'idle' and frame == 1) else 0
    if state == 'damage': off_y = -2
    breathe = 1 if (state == 'idle' and frame == 1) else 0

    # Colors from reference image
    c_armor = (40, 40, 45)
    c_green = (0, 150, 50)
    c_sash = (180, 255, 0)
    c_pants = (130, 0, 180)
    c_skin = (255, 200, 150)
    
    h_c = P['black']
    if trans in ['SSJ', 'SSJ2']: h_c = P['ssj_gold']
    if trans == 'Legendary Bizzar Mode': h_c = (150, 255, 0) # Bright Lime/Green hair

    bulky = 3 if trans == 'Legendary Bizzar Mode' else 0

    # Hair (Extremely spiky - keeping width constant)
    h_pts = [
        (10, 18+off_y), (5, 10+off_y), (12, 8+off_y), 
        (18, 0+off_y), (22, 0+off_y), (28, 8+off_y), 
        (35, 10+off_y), (30, 18+off_y), (20, 12+off_y)
    ]
    pygame.draw.polygon(surf, h_c, h_pts)

    # Face (Keeping width constant at 10)
    pygame.draw.rect(surf, c_skin, (15, 12+off_y, 10, 10))
    
    # Armor & Shoulder Pads (Body gets bulky)
    pygame.draw.rect(surf, c_armor, (10-bulky, 22+breathe, 20+bulky*2, 10)) # Chest
    pygame.draw.rect(surf, c_green, (8-bulky, 20+breathe, 6, 6)) # Left pad
    pygame.draw.rect(surf, c_green, (26+bulky, 20+breathe, 6, 6)) # Right pad
    pygame.draw.circle(surf, c_green, (20, 27+breathe), 3) # Chest gem

    # Sash (Lime Green wrap)
    pygame.draw.rect(surf, c_sash, (10-bulky, 32+breathe, 20+bulky*2, 6))
    
    # Pants (Purple)
    pygame.draw.rect(surf, c_pants, (12-bulky, 38, 7+bulky, 4)) # Left leg
    pygame.draw.rect(surf, c_pants, (21, 38, 7+bulky, 4)) # Right leg

    # Arms
    if state == 'attack':
        pygame.draw.rect(surf, c_skin, (28, 24, 12, 6))
        pygame.draw.rect(surf, c_armor, (28, 24, 4, 6)) # Wristband
    elif state == 'defense':
        pygame.draw.rect(surf, c_skin, (12-bulky, 18, 6, 12))
        pygame.draw.rect(surf, c_skin, (22+bulky, 18, 6, 12))
    else:
        pygame.draw.rect(surf, c_skin, (6-bulky, 24+breathe, 4, 10))
        pygame.draw.rect(surf, c_skin, (30+bulky, 24+breathe, 4, 10))

    # Eyes (Fixed position, not affected by bulky offset)
    e_c = (0,0,0) if trans == 'Base' else (255,255,255)
    if state == 'damage': e_c = (200, 0, 0)
    pygame.draw.rect(surf, e_c, (17, 15+off_y, 2, 2))
    pygame.draw.rect(surf, e_c, (21, 15+off_y, 2, 2))
def save_sprites():
    chars = [
        ('Goku', draw_goku), ('Vegeta', draw_vegeta), ('Vegito', draw_vegito),
        ('Gogeta', draw_gogeta), ('Goku Black', draw_goku_black),
        ('Majin Buu', draw_majin_buu), ('Piccolo', draw_piccolo),
        ('Freeza', draw_freeza), ('Broly', draw_broly), ('Gohan', draw_gohan),
        ('Baby', draw_baby)
    ]
    states = { 'idle': 2, 'attack': 1, 'damage': 1, 'fusion': 2, 'defense': 1 }
    
    for name, draw_func in chars:
        for trans in TRANSFORMATIONS:
            if name in ['Goku', 'Vegeta', 'Vegito', 'Gogeta']:
                if trans in ['Rose', 'SSJ3 Rose', 'Ultimate', 'Beast', 'Golden', 'Black', 'Super Baby 1', 'Super Baby 2', 'Golden Ape', 'Legendary Bizzar Mode']: continue
            elif name == 'Goku Black':
                if trans not in ['Base', 'Rose', 'SSJ3 Rose']: continue
            elif name == 'Gohan':
                if trans not in ['Base', 'SSJ', 'SSJ2', 'Ultimate', 'Beast']: continue
            elif name == 'Freeza':
                if trans not in ['Base', 'Golden', 'Black']: continue
            elif name == 'Baby':
                if trans not in ['Base', 'Super Baby 1', 'Super Baby 2', 'Golden Ape']: continue
            elif name == 'Broly':
                if trans not in ['Base', 'SSJ', 'SSJ2', 'Legendary Bizzar Mode']: continue
            elif name in ['Majin Buu', 'Piccolo']:
                if trans not in ['Base', 'Super Baby 1', 'Super Baby 2', 'Golden Ape']: continue
            else:
                if trans != 'Base': continue
            
            for state, frames in states.items():
                for f in range(frames):
                    surf = pygame.Surface((40, 40), pygame.SRCALPHA)
                    draw_func(surf, trans, state, f)
                    
                    if state == 'fusion':
                        glow_color = (255, 255, 255, 100 if f == 0 else 200)
                        pygame.draw.circle(surf, glow_color, (20, 20), 18, 2)

                    final_surf = pygame.transform.scale(surf, (80, 80))
                    t_filename = trans.lower().replace(' ', '_')
                    filename = f"assets/{name.lower().replace(' ', '_')}_{t_filename}_{state}_{f}.png"
                    pygame.image.save(final_surf, filename)
                    print(f"Generated {filename}")

if __name__ == "__main__":
    save_sprites()
    pygame.quit()
