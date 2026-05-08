import pygame
import os

# --- Configuration ---
PIXEL_GRID_SIZE = 30 
os.makedirs("assets", exist_ok=True)

# --- High Fidelity Palette ---
C = {
    ' ': None,
    'k': (0, 0, 0),         # Outline
    'w': (255, 255, 255),   # White (Eyes/Gloves)
    's': (255, 219, 172),   # Skin
    'S': (224, 172, 105),   # Skin Shadow
    'o': (255, 120, 0),     # Gi Orange
    'O': (180, 60, 0),      # Gi Shadow
    'b': (0, 80, 200),      # Blue
    'B': (0, 40, 120),      # Blue Shadow
    'h': (30, 30, 35),      # Hair Base (Black)
    'y': (255, 255, 100),   # SSJ Hair
    'Y': (200, 180, 0),     # SSJ Shadow
    'g': (0, 255, 255),     # Aura/Cyan
    'r': (255, 50, 50),     # God Red
    'c': (100, 200, 255),   # Blue Form
    'v': (255, 150, 255),   # Rose Form
    'p': (150, 0, 200),     # Purple (Piccolo/Frieza)
    'G': (0, 200, 0),       # Namek Green
    'm': (255, 150, 200),   # Buu Pink
    'M': (200, 100, 150),   # Buu Shadow
    'W': (240, 240, 240),   # Frieza White
    'A': (200, 200, 220),   # Frieza Shading
    'z': (100, 100, 100),   # Grey (Goku Black)
}

# --- Detailed Pixel Maps ---

# GOKU BASE - ICONIC SPIKY HAIR
GOKU_HAIR = [
    "          kkkkkk              ",
    "        kkkhhhhhkk            ",
    "      kkkhhhhhhhhkk           ",
    "    kkkhhhhhhhhhhhkk          ",
    "   kkhhhhhhhhhhhhhhkk         ",
    "  kkhhhhhhhhhhhhhhhkk         ",
    " kkhhhhhhhhhhhhhhhkk          ",
    "kkhhhhhhhhhhhhhhhhhk          ",
    "kkhhhhhhhhhhhhhhhhhk          ",
    "kkkkhhhhhhkkkhhhhhkk          "
]

GOKU_FACE = [
    "    kkkkkkkkkkkkkk            ",
    "    kssssssssssssk            ",
    "    ksswwssswwsssk            ",
    "    ksswwssswwsssk            ",
    "    kssssssssssssk            ",
    "    kssssssssssssk            "
]

# VEGETA BASE - UPWARD FLARE
VEGETA_HAIR = [
    "          kkkkkkkk            ",
    "        kkhhhhhhhhk           ",
    "       kkhhhhhhhhhhk          ",
    "      kkhhhhhhhhhhhhk         ",
    "     kkhhhhhhhhhhhhhhk        ",
    "    kkhhhhhhhhhhhhhhhhk       ",
    "   kkhhhhhhhhhhhhhhhhhhk      ",
    "  kkhhhhhhhhhhhhhhhhhhhhk     ",
    " kkhhhhhhhhhhhhhhhhhhhhhhk    ",
    "kkkhhhhhhhkkkkkhhhhhhhhkkk    "
]

# Body Template for Humanoids
def get_gi_body(c1, c1_s, c2, c2_s):
    return [
        f"      kk{c1*8}kk             ",
        f"     kk{c1*10}kk            ",
        f"    kk{c1*5}kk{c1*5}kk           ",
        f"   kk{c1*6}kk{c1*6}kk          ",
        f"   kk{c1*6}kk{c1*6}kk          ",
        f"     kk{c2*10}kk            ",
        f"      kk{c2*8}kk             ",
        f"     kk{c2*4}kk{c2*4}kk           ",
        f"    kk{c2*4}kk  kk{c2*4}kk          ",
        f"    kk{c2*4}kk  kk{c2*4}kk          ",
        f"    kkkkkk      kkkkkk        "
    ]

def render(hair, face, body, p_over=None):
    pal = C.copy()
    if p_over: pal.update(p_over)
    surf = pygame.Surface((30, 30), pygame.SRCALPHA)
    
    # Render layers with offsets to create character shape
    for y, row in enumerate(hair):
        for x, char in enumerate(row):
            if pal.get(char): surf.set_at((x, y), pal[char])
            
    for y, row in enumerate(face):
        for x, char in enumerate(row):
            if pal.get(char): surf.set_at((x+8, y+9), pal[char])
            
    for y, row in enumerate(body):
        for x, char in enumerate(row):
            if pal.get(char): surf.set_at((x+5, y+15), pal[char])
            
    return pygame.transform.scale(surf, (80, 80))

def main():
    pygame.init()
    
    # Goku
    g_body = get_gi_body('o', 'O', 'b', 'B')
    pygame.image.save(render(GOKU_HAIR, GOKU_FACE, g_body), "assets/goku_base.png")
    
    # Vegeta
    v_body = get_gi_body('w', 'A', 'b', 'B')
    pygame.image.save(render(VEGETA_HAIR, GOKU_FACE, v_body), "assets/vegeta_base.png")
    
    # Transformations logic - swap colors in maps
    ssj_hair = [r.replace('h', 'y') for r in GOKU_HAIR]
    pygame.image.save(render(ssj_hair, GOKU_FACE, g_body), "assets/goku_ssj.png")
    
    # ... more to follow if style is right ...
    print("Redesigned High-Fidelity assets generated!")

if __name__ == "__main__":
    main()
