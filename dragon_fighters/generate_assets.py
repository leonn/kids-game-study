import pygame
import os

# --- Setup ---
pygame.init()
os.makedirs('assets', exist_ok=True)

PLAYER_SIZE = 80
PIXEL_SIZE = 40 # 40x40 internal resolution

TRANSFORMATIONS = [
    'Base', 'SSJ', 'SSJ2', 'SSJ3', 'SSJ4', 'God', 'Blue', 'Super Saiyan Blue Evolution', 'Ultra Ego', 'Rose', 'SSJ3 Rose', 'Zamasu Damaged', 'Huge Zamasu', 'Ultimate', 'Beast', 'Golden', 'Black', 'Half Power', 'Full Power', 'Super Baby 1', 'Super Baby 2', 'Golden Ape', 'Orange Piccolo', 'Huge Orange Piccolo', 'Legendary Bizzar Mode'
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

GOKU_SAMPLE_GRID = None

def load_goku_sample_grid():
    global GOKU_SAMPLE_GRID
    if GOKU_SAMPLE_GRID is not None:
        return GOKU_SAMPLE_GRID
        
    goku_surf = pygame.image.load("gokusample.png")
    lines = [6, 19, 33, 46, 59, 73, 86, 99, 113, 126, 139, 153, 166, 179, 193, 206, 219, 233, 246, 259, 273, 286, 299, 313, 326, 339, 353, 366, 379, 393, 406, 419, 433, 446, 459, 473, 486, 499, 513, 526, 539, 553, 566, 579, 593, 606, 619, 633]
    cells = [(0, 5)]
    for i in range(1, len(lines)):
        cells.append((lines[i-1] + 1, lines[i] - 1))
    cells.append((634, 639))
    
    grid = []
    for y in range(48):
        row = []
        cy = (cells[y][0] + cells[y][1]) // 2
        for x in range(48):
            cx = (cells[x][0] + cells[x][1]) // 2
            color = goku_surf.get_at((cx, cy))
            row.append(color[:3])
        grid.append(row)
        
    GOKU_SAMPLE_GRID = grid
    return GOKU_SAMPLE_GRID

def draw_high_fid_vegeta(surf, trans, state, frame):
    grid = load_goku_sample_grid()
    
    def get_color_type(rgb):
        r, g, b = rgb
        if abs(r - g) < 8 and abs(g - b) < 8 and abs(r - b) < 8 and r > 180:
            return '.'
        if r < 80 and g < 80 and b < 80:
            return 'k'
        if b > 140 and r < 80 and g < 130:
            return 'b'
        if r > 180 and g > 50 and b < 60:
            if g > 150:
                return 'y'
            return 'o'
        if r > 200 and g > 150 and b > 100:
            return 's'
        if r > 130 and g > 100 and b > 50:
            return 'S'
        if r > 150 and g < 50 and b < 50:
            return 'r'
        return '?'

    type_grid = [[get_color_type(grid[y][x]) for x in range(48)] for y in range(48)]
    
    vegeta_grid = [['.'] * 48 for _ in range(48)]
    for y in range(48):
        for x in range(48):
            g_char = type_grid[y][x]
            if g_char == '.':
                continue
            
            # Face / skin stays skin
            if y < 21 and g_char in ['s', 'S']:
                vegeta_grid[y][x] = g_char
            # Torso mapping
            elif 21 <= y < 34:
                if g_char == 'o':
                    vegeta_grid[y][x] = 'w' # white chestplate
                elif g_char in ['s', 'S'] and 15 < x < 33:
                    vegeta_grid[y][x] = 'w' # white chestplate
                elif g_char in ['b', 'y']:
                    vegeta_grid[y][x] = 'b' # blue jumpsuit
                elif g_char == 'k':
                    vegeta_grid[y][x] = 'k'
                else:
                    vegeta_grid[y][x] = g_char
            # Gloves mapping
            elif 24 <= y < 32:
                if g_char in ['s', 'S'] and (x < 15 or x > 33):
                    vegeta_grid[y][x] = 'w' # white glove
                else:
                    vegeta_grid[y][x] = g_char
            # Pants mapping
            elif 34 <= y < 41:
                if g_char in ['o', 'y', 'b']:
                    vegeta_grid[y][x] = 'b'
                elif g_char == 'k':
                    vegeta_grid[y][x] = 'k'
                else:
                    vegeta_grid[y][x] = g_char
            # Boots mapping
            elif y >= 41:
                if g_char in ['b', 'r', 'y', 'o']:
                    vegeta_grid[y][x] = 'w' # white boots
                elif g_char == 'k':
                    vegeta_grid[y][x] = 'k'
                else:
                    vegeta_grid[y][x] = g_char
            else:
                vegeta_grid[y][x] = g_char

    # Clear old Goku hair in rows 0 to 19
    for y in range(20):
        for x in range(48):
            vegeta_grid[y][x] = '.'

    # Draw Vegeta's upward flaring hair
    hair_pixels = set()
    
    def fill_triangle(p1, p2, p3):
        xs = [p1[0], p2[0], p3[0]]
        ys = [p1[1], p2[1], p3[1]]
        min_y, max_y = max(0, min(ys)), min(47, max(ys))
        for y_coord in range(min_y, max_y + 1):
            x_intersects = []
            for edge in [(p1, p2), (p2, p3), (p3, p1)]:
                (x1, y1), (x2, y2) = edge
                if y1 == y2:
                    continue
                if min(y1, y2) <= y_coord <= max(y1, y2):
                    t_val = (y_coord - y1) / (y2 - y1)
                    x_intersects.append(x1 + t_val * (x2 - x1))
            if len(x_intersects) >= 2:
                min_x = max(0, int(round(min(x_intersects))))
                max_x = min(47, int(round(max(x_intersects))))
                for x_coord in range(min_x, max_x + 1):
                    hair_pixels.add((x_coord, y_coord))

    # Flame hair spikes:
    fill_triangle((24, 1), (18, 19), (30, 19))
    fill_triangle((14, 3), (11, 12), (22, 19))
    fill_triangle((34, 3), (37, 12), (26, 19))
    fill_triangle((10, 8), (11, 16), (19, 19))
    fill_triangle((38, 8), (37, 16), (29, 19))
    fill_triangle((18, 19), (24, 15), (30, 19))
    
    for (x, y) in hair_pixels:
        if 0 <= y < 20 and 0 <= x < 48:
            vegeta_grid[y][x] = 'h'

    # Widow's peak
    vegeta_grid[19][23] = 'h'
    vegeta_grid[19][24] = 'h'
    vegeta_grid[19][25] = 'h'
    vegeta_grid[20][24] = 'h'

    # 1. Idle breathing animation
    if state == 'idle' and frame == 1:
        new_grid = [['.'] * 48 for _ in range(48)]
        for y in range(34, 48):
            new_grid[y] = list(vegeta_grid[y])
        for y in range(34):
            if y > 0:
                new_grid[y-1] = list(vegeta_grid[y])
        vegeta_grid = new_grid

    # 2. Attack state (Punch / Kick)
    elif state == 'attack':
        # Add energy flare at front hand
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if 0 <= 14+dy < 48 and 0 <= 28+dx < 48:
                    if dx*dx + dy*dy <= 9:
                        vegeta_grid[14+dy][28+dx] = 'y'
                        
    # 3. Damage state
    elif state == 'damage':
        new_grid = [['.'] * 48 for _ in range(48)]
        for y in range(48):
            if y > 1:
                new_grid[y-2] = list(vegeta_grid[y])
        vegeta_grid = new_grid
        
    # 4. Defense state
    elif state == 'defense':
        for y in range(22, 26):
            for x in range(18, 30):
                vegeta_grid[y][x] = 'w'

    # Auto Outline
    final_grid = [['.'] * 48 for _ in range(48)]
    for y in range(48):
        for x in range(48):
            c = vegeta_grid[y][x]
            if c != '.':
                final_grid[y][x] = c
            else:
                has_neighbor = False
                for dy in [-1, 0, 1]:
                    for dx in [-1, 0, 1]:
                        if dy == 0 and dx == 0:
                            continue
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < 48 and 0 <= nx < 48:
                            if vegeta_grid[ny][nx] != '.':
                                has_neighbor = True
                                break
                    if has_neighbor:
                        break
                if has_neighbor:
                    final_grid[y][x] = 'k'

    hair_color = (0, 0, 0)
    suit_color = (0, 80, 200)
    fur_color = None
    
    if trans in ['SSJ', 'SSJ2', 'SSJ3']:
        hair_color = (255, 255, 0)
    elif trans == 'God':
        hair_color = (255, 50, 50)
    elif trans == 'Blue':
        hair_color = (0, 220, 255)
    elif trans == 'Rose':
        hair_color = (255, 100, 255)
    elif trans == 'SSJ4':
        hair_color = (50, 0, 0)
        suit_color = (120, 50, 150)
        fur_color = (220, 50, 50)
        
    color_map = {
        'k': (0, 0, 0, 255),
        'b': suit_color + (255,),
        'w': (245, 245, 245, 255),
        'y': (255, 204, 0, 255),
        's': (255, 219, 172, 255),
        'S': (224, 172, 105, 255),
        'h': hair_color + (255,),
        'r': (255, 0, 0, 255)
    }
    
    for y in range(48):
        for x in range(48):
            char = final_grid[y][x]
            if char == '.':
                surf.set_at((x, y), (0, 0, 0, 0))
            else:
                col = color_map.get(char, (0, 0, 0, 255))
                if trans == 'SSJ4' and fur_color and char == 'w' and 21 <= y < 34:
                    col = fur_color + (255,)
                surf.set_at((x, y), col)

def draw_vegeta(surf, trans, state, frame):
    draw_high_fid_vegeta(surf, trans, state, frame)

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

def draw_fused_zamasu(surf, trans, state, frame):
    off_y = 1 if (state == 'idle' and frame == 1) else 0
    if state == 'damage': off_y = -2
    breathe = 1 if (state == 'idle' and frame == 1) else 0

    is_damaged = trans == 'Zamasu Damaged'
    is_huge = trans == 'Huge Zamasu'
    skin = (205, 236, 205)
    skin_s = (132, 184, 132)
    corrupt = (144, 70, 170)
    halo = (255, 110, 255) if is_damaged else (255, 210, 255)
    sash = (178, 20, 170) if trans == 'Base' else (220, 80, 220)
    pants = (42, 36, 54)
    boots = (245, 245, 245)
    vest = (18, 18, 26)
    bulky = 4 if is_huge else 0

    # Short swept divine hair for every form. No SSJ3/long hair on Zamasu.
    hair = (238, 238, 255) if not is_damaged else (232, 210, 244)
    pygame.draw.polygon(surf, hair, [(20, 1+off_y), (27, 3+off_y), (35, 8+off_y), (29, 10+off_y), (34, 16+off_y), (25, 14+off_y), (22, 20+off_y), (17, 14+off_y), (8, 16+off_y), (13, 10+off_y), (6, 8+off_y), (14, 3+off_y)])
    pygame.draw.polygon(surf, (190, 190, 220), [(19, 5+off_y), (24, 5+off_y), (21, 16+off_y)])

    # Green face, pointed ears, Potara. Transformed forms have a clear purple half-face.
    pygame.draw.polygon(surf, skin, [(11, 14+off_y), (15, 12+off_y), (15, 18+off_y)])
    pygame.draw.polygon(surf, skin, [(29, 14+off_y), (25, 12+off_y), (25, 18+off_y)])
    pygame.draw.rect(surf, skin, (15, 11+off_y, 10, 11))
    pygame.draw.rect(surf, skin_s, (15, 20+off_y, 10, 2))
    if is_damaged or is_huge:
        pygame.draw.polygon(surf, corrupt, [(20, 11+off_y), (25, 11+off_y), (25, 22+off_y), (20, 22+off_y)])
        pygame.draw.polygon(surf, corrupt, [(29, 14+off_y), (25, 12+off_y), (25, 18+off_y)])
        pygame.draw.line(surf, halo, (21, 12+off_y), (24, 21+off_y), 1)
    eye = (255, 80, 255) if (is_damaged or is_huge) else (0, 0, 0)
    if state == 'damage':
        pygame.draw.line(surf, (0, 0, 0), (17, 15+off_y), (19, 17+off_y), 1)
        pygame.draw.line(surf, (0, 0, 0), (23, 15+off_y), (21, 17+off_y), 1)
    else:
        pygame.draw.rect(surf, (255, 255, 255), (17, 15+off_y, 2, 2))
        pygame.draw.rect(surf, (255, 255, 255), (21, 15+off_y, 2, 2))
        pygame.draw.rect(surf, eye, (17, 15+off_y, 1, 1))
        pygame.draw.rect(surf, eye, (21, 15+off_y, 1, 1))
    pygame.draw.circle(surf, (255, 220, 0), (13, 18+off_y), 1)
    pygame.draw.circle(surf, (255, 220, 0), (27, 18+off_y), 1)

    # Zamasu Damaged/Huge Zamasu: corrupted purple right side, bigger on Huge.
    if is_damaged or is_huge:
        pygame.draw.polygon(surf, corrupt, [(24, 18+off_y), (30+bulky, 17+off_y), (30+bulky, 24+off_y), (24, 23+off_y)])
        pygame.draw.circle(surf, halo, (29, 20+off_y), 1)

    # Kai tunic: black vest over grey robes, purple sash, white boots.
    pygame.draw.rect(surf, (156, 156, 166), (10-bulky, 22+breathe, 20+bulky*2, 14-breathe))
    pygame.draw.rect(surf, vest, (12-bulky, 22+breathe, 16+bulky*2, 11-breathe))
    pygame.draw.polygon(surf, (210, 210, 220), [(14-bulky, 22+breathe), (26+bulky, 22+breathe), (20, 29+breathe)])
    pygame.draw.rect(surf, sash, (10-bulky, 30+breathe, 20+bulky*2, 3))
    pygame.draw.rect(surf, pants, (12-bulky, 35, 6+bulky, 4))
    pygame.draw.rect(surf, pants, (22, 35, 6+bulky, 4))
    pygame.draw.rect(surf, boots, (11-bulky, 38, 8+bulky, 2))
    pygame.draw.rect(surf, boots, (21, 38, 8+bulky, 2))

    if state == 'attack':
        pygame.draw.rect(surf, skin, (25, 23, 15, 5))
        pygame.draw.rect(surf, halo, (32, 22, 8, 2))
        pygame.draw.rect(surf, halo, (34, 26, 6, 2))
        pygame.draw.rect(surf, skin, (6-bulky, 24, 4+bulky, 9))
    elif state == 'defense':
        pygame.draw.rect(surf, skin, (10-bulky, 18, 7+bulky, 14))
        pygame.draw.rect(surf, corrupt if (is_damaged or is_huge) else skin, (23, 18, 7+bulky, 14))
        pygame.draw.arc(surf, halo, (7-bulky, 13, 26+bulky*2, 25), 0, 3.14, 2)
    else:
        pygame.draw.rect(surf, skin, (6-bulky, 23+breathe, 5+bulky, 11))
        right_arm = corrupt if (is_damaged or is_huge) else skin
        pygame.draw.rect(surf, right_arm, (29, 23+breathe, 5+bulky, 11))
        if state == 'charge':
            pygame.draw.circle(surf, halo, (20, 20), 18, 1)
            pygame.draw.circle(surf, halo, (20, 20), 13, 1)

    if state == 'fusion':
        pygame.draw.line(surf, halo, (7, 8), (33, 34), 1)
        pygame.draw.line(surf, halo, (33, 8), (7, 34), 1)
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

    is_orange = trans in ['Orange Piccolo', 'Huge Orange Piccolo']
    is_huge = trans == 'Huge Orange Piccolo'
    skin = (238, 112, 28) if is_orange else P['green']
    skin_s = (165, 61, 18) if is_orange else P['green_s']
    muscle = (255, 166, 70) if is_orange else P['pink']
    gi = (70, 25, 135) if is_orange else P['purple']
    gi_s = (35, 10, 82) if is_orange else P['purple_s']

    if is_huge:
        # Huge Orange Piccolo: fills most of the sprite, bulky shoulders/arms.
        pygame.draw.rect(surf, skin, (12, 3+off_y, 16, 15))
        pygame.draw.rect(surf, skin_s, (12, 15+off_y, 16, 3))
        pygame.draw.rect(surf, (0, 0, 0), (15, 9+off_y, 3, 2))
        pygame.draw.rect(surf, (0, 0, 0), (22, 9+off_y, 3, 2))
        pygame.draw.rect(surf, skin, (6, 18+breathe, 28, 18-breathe))
        pygame.draw.rect(surf, gi, (10, 24+breathe, 20, 14-breathe))
        pygame.draw.rect(surf, gi_s, (10, 34, 20, 3))
        pygame.draw.rect(surf, P['blue'], (10, 31, 20, 3))
        if state == 'attack':
            pygame.draw.rect(surf, skin, (27, 18, 13, 8))
            pygame.draw.rect(surf, muscle, (28, 20, 5, 4))
        elif state == 'defense':
            pygame.draw.rect(surf, skin, (7, 16, 10, 16))
            pygame.draw.rect(surf, skin, (23, 16, 10, 16))
        else:
            pygame.draw.rect(surf, skin, (2, 18+breathe, 8, 18))
            pygame.draw.rect(surf, muscle, (4, 23+breathe, 4, 6))
            pygame.draw.rect(surf, skin, (30, 18+breathe, 8, 18))
            pygame.draw.rect(surf, muscle, (32, 23+breathe, 4, 6))
        pygame.draw.rect(surf, gi_s, (8, 37, 8, 3))
        pygame.draw.rect(surf, gi_s, (24, 37, 8, 3))
        return

    # Base Piccolo keeps turban/cape; Orange Piccolo drops them and uses orange skin.
    if not is_orange:
        pygame.draw.rect(surf, P['white'], (10, 16+breathe, 20, 6)) # Cape top
        pygame.draw.rect(surf, P['white'], (13, 5+off_y, 14, 6)) # Turban
    # Face
    pygame.draw.rect(surf, skin, (15, 10+off_y, 10, 10))
    pygame.draw.rect(surf, skin_s, (15, 18+off_y, 10, 2))
    pygame.draw.rect(surf, (0, 0, 0), (17, 14+off_y, 2, 2))
    pygame.draw.rect(surf, (0, 0, 0), (21, 14+off_y, 2, 2))
    # Gi
    pygame.draw.rect(surf, gi, (11, 22+breathe, 18, 14-breathe))
    pygame.draw.rect(surf, gi_s, (11, 32, 18, 2))
    pygame.draw.rect(surf, P['blue'], (11, 30, 18, 2))
    
    # Arms
    if state == 'attack':
        pygame.draw.rect(surf, skin, (28, 22, 12, 6))
    elif state == 'defense':
        guard = P['white'] if not is_orange else skin
        pygame.draw.rect(surf, guard, (8, 18, 24, 18))
    else:
        pygame.draw.rect(surf, skin, (7, 22+breathe, 4, 10))
        pygame.draw.rect(surf, muscle, (8, 24+breathe, 2, 4)) # Muscle
        pygame.draw.rect(surf, skin, (29, 22+breathe, 4, 10))
        pygame.draw.rect(surf, muscle, (30, 24+breathe, 2, 4))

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

def draw_jiren(surf, trans, state, frame):
    off_y = 1 if (state == 'idle' and frame == 1) else 0
    if state == 'damage': off_y = -2
    breathe = 1 if (state == 'idle' and frame == 1) else 0

    c_skin = (210, 95, 90)
    h_c = (210, 190, 235)

    # Jiren has a fully light-purple, round head.
    pygame.draw.ellipse(surf, h_c, (11, 8+off_y, 18, 18))

    e_c = (0, 0, 0)
    pygame.draw.rect(surf, e_c, (17, 15+off_y, 2, 2))
    pygame.draw.rect(surf, e_c, (21, 15+off_y, 2, 2))

    c_jumpsuit = (55, 25, 35)
    c_vest = (180, 40, 35)
    c_wrist = (235, 235, 235)

    if trans == 'Full Power':
        # The shirt is torn away, leaving the chest exposed with ragged vest pieces.
        pygame.draw.polygon(surf, c_skin, [(10, 22 + breathe), (30, 22 + breathe), (28, 34), (12, 34)])
        pygame.draw.polygon(surf, c_vest, [(10, 22 + breathe), (14, 22 + breathe), (13, 29), (10, 27)])
        pygame.draw.polygon(surf, c_vest, [(26, 22 + breathe), (30, 22 + breathe), (30, 27), (27, 29)])
        pygame.draw.polygon(surf, c_vest, [(12, 31), (17, 32), (15, 35), (11, 34)])
        pygame.draw.polygon(surf, c_vest, [(23, 32), (28, 31), (29, 34), (25, 35)])
    else:
        pygame.draw.rect(surf, c_jumpsuit, (10, 22 + breathe, 20, 14 - breathe))
        pygame.draw.rect(surf, c_vest, (10, 22 + breathe, 4, 10))
        pygame.draw.rect(surf, c_vest, (26, 22 + breathe, 4, 10))
        pygame.draw.rect(surf, c_vest, (10, 30 + breathe, 20, 4))

    if state == 'attack':
        pygame.draw.rect(surf, c_jumpsuit, (25, 24, 15, 6))
        pygame.draw.rect(surf, c_wrist, (35, 24, 3, 6))
        pygame.draw.rect(surf, c_jumpsuit, (6, 24, 4, 10))
    elif state == 'defense':
        pygame.draw.rect(surf, c_jumpsuit, (12, 18, 6, 12))
        pygame.draw.rect(surf, c_jumpsuit, (22, 18, 6, 12))
        pygame.draw.rect(surf, c_wrist, (12, 26, 6, 3))
        pygame.draw.rect(surf, c_wrist, (22, 26, 6, 3))
    else:
        pygame.draw.rect(surf, c_jumpsuit, (6, 24 + breathe, 4, 10))
        pygame.draw.rect(surf, c_jumpsuit, (30, 24 + breathe, 4, 10))
        pygame.draw.rect(surf, c_wrist, (6, 32 + breathe, 4, 2))
        pygame.draw.rect(surf, c_wrist, (30, 32 + breathe, 4, 2))

    pygame.draw.rect(surf, (30, 30, 30), (12, 36, 6, 4))
    pygame.draw.rect(surf, (30, 30, 30), (22, 36, 6, 4))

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
        ('Fused Zamasu', draw_fused_zamasu),
        ('Majin Buu', draw_majin_buu), ('Piccolo', draw_piccolo),
        ('Freeza', draw_freeza), ('Broly', draw_broly), ('Gohan', draw_gohan),
        ('Baby', draw_baby), ('Jiren', draw_jiren)
    ]
    states = { 'idle': 2, 'attack': 1, 'damage': 1, 'fusion': 2, 'defense': 1, 'charge': 2, 'punch': 1, 'kick': 1 }
    
    for name, draw_func in chars:
        for trans in TRANSFORMATIONS:
            if name in ['Goku', 'Vegeta', 'Vegito', 'Gogeta']:
                if trans in ['Rose', 'SSJ3 Rose', 'Zamasu Damaged', 'Huge Zamasu', 'Ultimate', 'Beast', 'Golden', 'Black', 'Super Baby 1', 'Super Baby 2', 'Golden Ape', 'Orange Piccolo', 'Huge Orange Piccolo', 'Legendary Bizzar Mode']: continue
            elif name == 'Goku Black':
                if trans not in ['Base', 'Rose', 'SSJ3 Rose']: continue
            elif name == 'Fused Zamasu':
                if trans not in ['Base', 'Zamasu Damaged', 'Huge Zamasu']: continue
            elif name == 'Gohan':
                if trans not in ['Base', 'SSJ', 'SSJ2', 'Ultimate', 'Beast']: continue
            elif name == 'Freeza':
                if trans not in ['Base', 'Golden', 'Black']: continue
            elif name == 'Baby':
                if trans not in ['Base', 'Super Baby 1', 'Super Baby 2', 'Golden Ape']: continue
            elif name == 'Broly':
                if trans not in ['Base', 'SSJ', 'SSJ2', 'Legendary Bizzar Mode']: continue
            elif name == 'Jiren':
                if trans not in ['Base', 'Half Power', 'Full Power']: continue
            elif name in ['Majin Buu', 'Piccolo']:
                if name == 'Piccolo':
                    if trans not in ['Base', 'Orange Piccolo', 'Huge Orange Piccolo']: continue
                elif trans not in ['Base', 'Super Baby 1', 'Super Baby 2', 'Golden Ape']: continue
            else:
                if trans != 'Base': continue
            
            for state, frames in states.items():
                for f in range(frames):
                    if name == 'Vegeta':
                        surf = pygame.Surface((48, 48), pygame.SRCALPHA)
                    else:
                        surf = pygame.Surface((40, 40), pygame.SRCALPHA)
                    render_state = 'attack' if state == 'punch' else state
                    draw_func(surf, trans, render_state, f)
                    
                    if render_state == 'fusion':
                        glow_color = (255, 255, 255, 100 if f == 0 else 200)
                        pygame.draw.circle(surf, glow_color, (20, 20), 18, 2)

                    final_surf = pygame.transform.scale(surf, (PLAYER_SIZE, PLAYER_SIZE))
                    t_filename = trans.lower().replace(' ', '_')
                    filename = f"assets/{name.lower().replace(' ', '_')}_{t_filename}_{state}_{f}.png"
                    pygame.image.save(final_surf, filename)
                    print(f"Generated {filename}")

if __name__ == "__main__":
    save_sprites()
    # Override Goku with the higher-fidelity sample-style sprite sheet.
    # Keeps the legacy generator for all other characters, while making Goku
    # match gokusample.png's chunky black outline, wide stance, big hair, and
    # form/state variations used by dragon_fighters.py.
    try:
        from generate_goku_sample_style_assets import main as generate_sample_goku
        generate_sample_goku()
    except Exception as exc:
        print(f"Warning: sample-style Goku generation failed: {exc}")
    try:
        from generate_vegeta_sample_style_assets import main as generate_sample_vegeta
        generate_sample_vegeta()
    except Exception as exc:
        print(f"Warning: sample-style Vegeta generation failed: {exc}")
    pygame.quit()
