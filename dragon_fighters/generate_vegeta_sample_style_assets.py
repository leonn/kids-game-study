import os
import pygame

pygame.init()
os.makedirs('assets', exist_ok=True)

# Higher-density source-matched Vegeta sheet: 48x48 authored pixels, 2x output.
# Matches the high-fidelity style of gokusample.png, with widow's peak,
# upward flaring flame hair, white chestplate armor with gold straps,
# white gloves, white boots with gold toes, and blue jumpsuit.
CANVAS = 48
OUT = 80

LINE = (0, 0, 0, 255)
BLACK = (8, 8, 10, 255)
HAIR_D = (35, 35, 33, 255)
SKIN = (238, 165, 102, 255)
SKIN_L = (255, 205, 150, 255)
SKIN_S = (165, 92, 54, 255)
WHITE = (245, 245, 245, 255)
WHITE_S = (180, 180, 190, 255)
BLUE = (18, 68, 220, 255)
BLUE_L = (40, 132, 255, 255)
BLUE_S = (6, 28, 118, 255)
RED = (210, 35, 18, 255)
GOLD = (255, 224, 30, 255)
GOLD_L = (255, 246, 110, 255)
GOLD_S = (190, 130, 0, 255)
CYAN = (58, 205, 255, 255)
CYAN_S = (10, 120, 188, 255)
BLUE_EVOLUTION = (35, 95, 220, 255)
BLUE_EVOLUTION_S = (8, 35, 120, 255)
BLUE_EVOLUTION_L = (125, 225, 255, 255)
ULTRA_EGO = (150, 45, 220, 255)
ULTRA_EGO_S = (70, 12, 120, 255)
ULTRA_EGO_L = (225, 145, 255, 255)
GOD = (225, 35, 50, 255)
GOD_S = (130, 5, 20, 255)
SSJ4 = (76, 15, 25, 255)
SSJ4_S = (30, 4, 12, 255)

FORMS = {
    'base': dict(hair=BLACK, hair_s=HAIR_D, eye=BLACK, suit=BLUE, suit_l=BLUE_L, suit_s=BLUE_S, armor=WHITE, armor_s=WHITE_S, strap=GOLD),
    'ssj': dict(hair=GOLD, hair_s=GOLD_S, hair_l=GOLD_L, eye=(20, 190, 210, 255), suit=BLUE, suit_l=BLUE_L, suit_s=BLUE_S, armor=WHITE, armor_s=WHITE_S, strap=GOLD),
    'ssj2': dict(hair=GOLD_L, hair_s=GOLD_S, hair_l=WHITE, eye=(0, 225, 255, 255), suit=BLUE, suit_l=BLUE_L, suit_s=BLUE_S, armor=WHITE, armor_s=WHITE_S, strap=GOLD),
    'ssj3': dict(hair=GOLD, hair_s=GOLD_S, hair_l=GOLD_L, eye=(0, 225, 255, 255), suit=BLUE, suit_l=BLUE_L, suit_s=BLUE_S, armor=WHITE, armor_s=WHITE_S, strap=GOLD),
    'ssj4': dict(hair=SSJ4, hair_s=SSJ4_S, eye=(255, 225, 42, 255), eye_outline=(230, 0, 0, 255), suit=(120, 50, 150, 255), suit_l=(160, 80, 200, 255), suit_s=(80, 20, 100, 255), armor=(210, 35, 18, 255), armor_s=(130, 5, 20, 255), strap=GOLD_S), # SSJ4 has red fur, dark pants
    'god': dict(hair=GOD, hair_s=GOD_S, hair_l=(255, 95, 90, 255), eye=(255, 80, 80, 255), suit=BLUE, suit_l=BLUE_L, suit_s=BLUE_S, armor=WHITE, armor_s=WHITE_S, strap=GOLD),
    'blue': dict(hair=CYAN, hair_s=CYAN_S, hair_l=(165, 245, 255, 255), eye=(160, 245, 255, 255), suit=BLUE, suit_l=BLUE_L, suit_s=BLUE_S, armor=WHITE, armor_s=WHITE_S, strap=GOLD),
    'super_saiyan_blue_evolution': dict(hair=BLUE_EVOLUTION, hair_s=BLUE_EVOLUTION_S, hair_l=BLUE_EVOLUTION_L, eye=(180, 245, 255, 255), suit=BLUE, suit_l=BLUE_L, suit_s=BLUE_S, armor=WHITE, armor_s=WHITE_S, strap=GOLD),
    'ultra_ego': dict(hair=ULTRA_EGO, hair_s=ULTRA_EGO_S, hair_l=ULTRA_EGO_L, eye=(255, 90, 180, 255), no_eyebrows=True, suit=BLUE, suit_l=BLUE_L, suit_s=BLUE_S, armor=WHITE, armor_s=WHITE_S, strap=GOLD),
}

STATES = {'idle': 2, 'attack': 1, 'damage': 1, 'fusion': 2, 'defense': 1, 'charge': 2}
LEGACY_ACTIONS = {'punch': 1, 'kick': 1}

def poly(s, pts, c, outline=LINE, thickness=1):
    for dx in range(-thickness, thickness + 1):
        for dy in range(-thickness, thickness + 1):
            if dx or dy:
                pygame.draw.polygon(s, outline, [(x + dx, y + dy) for x, y in pts])
    pygame.draw.polygon(s, c, pts)

def rect(s, r, c, outline=LINE):
    x, y, w, h = r
    pygame.draw.rect(s, outline, (x - 1, y - 1, w + 2, h + 2))
    pygame.draw.rect(s, c, r)

def block(s, r, c):
    pygame.draw.rect(s, c, r)

def draw_hair(s, form_name, form, yoff):
    h, hs = form['hair'], form['hair_s']
    hl = form.get('hair_l', h)
    
    # Vegeta's flame hair shape (tall, flaring out, and spiky)
    poly(s, [
        (21, 17+yoff), (16, 12+yoff), (10, 6+yoff), (17, 8+yoff), 
        (24, -2+yoff), (31, 8+yoff), (38, 6+yoff), (32, 12+yoff), (27, 17+yoff)
    ], h)
    
    # Additional spikes to fill out the sides and make it flare wider
    poly(s, [(14, 11+yoff), (7, 4+yoff), (13, 8+yoff)], h)
    poly(s, [(34, 11+yoff), (41, 4+yoff), (35, 8+yoff)], h)
    poly(s, [(11, 7+yoff), (5, 0+yoff), (10, 4+yoff)], h)
    poly(s, [(37, 7+yoff), (43, 0+yoff), (38, 4+yoff)], h)
    
    # Highlights (left side of spikes)
    block(s, (23, 2+yoff, 3, 13), hl)
    block(s, (16, 7+yoff, 2, 7), hl)
    block(s, (10, 5+yoff, 2, 4), hl)
    
    # Shadows (right side of spikes)
    block(s, (26, 4+yoff, 3, 11), hs)
    block(s, (32, 7+yoff, 2, 7), hs)
    block(s, (37, 5+yoff, 2, 4), hs)

def draw_face(s, form, yoff, state):
    # Vegeta's face skin
    poly(s, [(24,13+yoff),(34,13+yoff),(37,19+yoff),(34,27+yoff),(25,27+yoff),(22,20+yoff)], SKIN)
    block(s, (26,14+yoff,5,3), SKIN_L)
    block(s, (33,18+yoff,2,7), SKIN_S)
    
    # Prominent Widow's peak hairline: a sharp V shape dipping down in the center of the forehead
    poly(s, [(21, 13+yoff), (26, 18+yoff), (27, 18+yoff), (32, 13+yoff), (27, 13+yoff)], form['hair'])
    
    # Vegeta's signature sharp, slanted eyes and thick slanted eyebrows
    eb_color = form['hair'] # Eyebrows match hair color
    
    if state == 'damage':
        # Crossed/squinting eyes during damage
        c = form.get('eye_outline', LINE)
        pygame.draw.line(s, c, (26, 18+yoff), (29, 20+yoff), 1)
        pygame.draw.line(s, c, (31, 20+yoff), (34, 18+yoff), 1)
    else:
        # Slanted eyes: outer edges higher, inner edges lower
        poly(s, [(26, 18+yoff), (30, 19+yoff), (29, 22+yoff), (26, 21+yoff)], WHITE)
        poly(s, [(31, 19+yoff), (35, 18+yoff), (35, 21+yoff), (32, 22+yoff)], WHITE)
        
        # Pupils
        block(s, (28, 19+yoff, 1, 2), form['eye'])
        block(s, (32, 19+yoff, 1, 2), form['eye'])
        
        # Ultra Ego has no eyebrows; other forms keep Vegeta's angry eyebrows.
        if not form.get('no_eyebrows'):
            poly(s, [(24, 16+yoff), (30, 18+yoff), (29, 19+yoff), (24, 17+yoff)], eb_color)
            poly(s, [(31, 18+yoff), (37, 16+yoff), (37, 17+yoff), (32, 19+yoff)], eb_color)

    # Mouth: smirk or open screaming mouth
    if state == 'charge':
        poly(s, [(27, 23+yoff), (32, 23+yoff), (29, 26+yoff)], LINE)
        block(s, (28, 24+yoff, 3, 1), RED)
    else:
        pygame.draw.line(s, LINE, (27, 24+yoff), (31, 23+yoff), 1)

def draw_torso_and_arms(s, form, yoff, state, frame):
    breathe = 1 if state in ('idle', 'charge') and frame == 1 else 0
    
    # Blue jumpsuit base showing on sides
    poly(s, [(14, 25+yoff+breathe), (17, 24+yoff+breathe), (15, 34+yoff), (12, 32+yoff)], form['suit_s'])
    poly(s, [(31, 24+yoff+breathe), (34, 25+yoff+breathe), (36, 32+yoff), (33, 34+yoff)], form['suit_s'])
    
    # White Chestplate Armor
    poly(s, [(17, 23+yoff+breathe), (31, 23+yoff+breathe), (33, 33+yoff), (29, 39+yoff), (19, 39+yoff), (15, 33+yoff)], form['armor'])
    block(s, (18, 24+yoff+breathe, 4, 12), form['armor'])
    block(s, (28, 26+yoff+breathe, 4, 10), form['armor_s'])
    
    # Yellow straps
    poly(s, [(15, 23+yoff+breathe), (18, 23+yoff+breathe), (17, 31+yoff), (14, 31+yoff)], form['strap'])
    poly(s, [(30, 23+yoff+breathe), (33, 23+yoff+breathe), (34, 31+yoff), (31, 31+yoff)], form['strap'])
    
    # Horizontal rib lines on armor
    block(s, (18, 30+yoff+breathe, 12, 1), WHITE_S)
    block(s, (19, 34+yoff+breathe, 10, 1), WHITE_S)
    
    if state in ('attack', 'punch'):
        # White glove punching forward
        rect(s, (4,18+yoff,7,7), WHITE)
        block(s, (7,19+yoff,3,4), WHITE_S)
        rect(s, (10,18+yoff,10,6), form['suit'])
        rect(s, (19,18+yoff,5,6), WHITE)
        block(s, (21,18+yoff,2,6), WHITE_S)
        rect(s, (34,27+yoff,5,8), form['suit_s'])
        rect(s, (34,34+yoff,5,3), WHITE)
    elif state == 'defense':
        rect(s, (16,18+yoff,6,13), WHITE)
        rect(s, (29,18+yoff,6,13), WHITE)
        rect(s, (16,28+yoff,6,3), WHITE_S)
        rect(s, (29,28+yoff,6,3), WHITE_S)
    else:
        # Normal arms
        rect(s, (11,25+yoff+breathe,5,10), form['suit'])
        rect(s, (10,33+yoff+breathe,5,3), WHITE)
        rect(s, (35,27+yoff+breathe,5,9), form['suit_s'])
        rect(s, (35,35+yoff+breathe,5,3), WHITE)

def draw_legs(s, form, yoff, state):
    if state == 'damage':
        poly(s, [(18,37+yoff),(30,37+yoff),(34,45+yoff),(20,45+yoff)], form['suit_s'])
        rect(s, (12,43+yoff,11,4), WHITE)
        rect(s, (30,43+yoff,11,4), WHITE)
        return
    if state == 'kick':
        poly(s, [(17,37+yoff),(25,37+yoff),(19,47+yoff),(9,47+yoff)], form['suit'])
        rect(s, (5,43+yoff,11,4), WHITE)
        poly(s, [(28,35+yoff),(43,31+yoff),(47,34+yoff),(36,40+yoff)], form['suit'])
        rect(s, (41,31+yoff,7,5), WHITE)
        block(s, (43,32+yoff,3,2), GOLD)
        return
        
    # Blue jumpsuit pants with wide stance touching the floor
    poly(s, [(17,36+yoff),(25,36+yoff),(18,47+yoff),(7,47+yoff)], form['suit'])
    block(s, (10,37+yoff,9,4), form['suit_l'])
    block(s, (12,42+yoff,7,3), form['suit_s'])
    
    poly(s, [(28,36+yoff),(36,36+yoff),(43,47+yoff),(32,47+yoff)], form['suit'])
    block(s, (31,37+yoff,10,4), form['suit_l'])
    block(s, (34,42+yoff,7,3), form['suit_s'])
    
    # White boots touching the floor (Y=47/48)
    rect(s, (2,43+yoff,13,5), WHITE)
    rect(s, (35,43+yoff,12,5), WHITE)
    # Gold toes on boots
    block(s, (2,44+yoff,3,2), form['strap'])
    block(s, (44,44+yoff,3,2), form['strap'])

def draw_tail_or_aura(form_name, s, form, state, frame):
    if form_name == 'ssj4':
        sway = 1 if frame else 0
        poly(s, [(14,32),(7,36+sway),(4,31+sway),(9,27),(15,29)], SSJ4)
    if state in ('charge', 'fusion'):
        color = form['hair'] if form['hair'] != BLACK else (0, 220, 255, 255)
        for pts in [[(24,2),(12,9),(6,28),(15,46),(33,46),(42,27),(36,9)], [(24,6),(15,14),(11,29),(20,43),(32,41),(38,26),(33,12)]]:
            pygame.draw.lines(s, (*color[:3], 150), True, pts, 1)
        if frame == 1:
            block(s, (5,22,2,2), WHITE); block(s, (41,17,2,2), WHITE); block(s, (24,5,2,2), WHITE)
    if form_name == 'super_saiyan_blue_evolution' and frame == 1:
        # Small white pixels make the light and dark blue hair sparkle.
        for x, y in [(8, 5), (40, 8), (6, 25), (42, 29), (24, 1)]:
            block(s, (x, y, 2, 2), WHITE)

def draw_sprite(form_name, state, frame):
    form = FORMS[form_name]
    s = pygame.Surface((CANVAS, CANVAS), pygame.SRCALPHA)
    yoff = -3 if state == 'damage' else (1 if state in ('idle', 'charge') and frame == 1 else 0)
    draw_tail_or_aura(form_name, s, form, state, frame)
    draw_hair(s, form_name, form, yoff)
    draw_face(s, form, yoff, state)
    draw_torso_and_arms(s, form, yoff, state, frame)
    draw_legs(s, form, yoff, state)
    if state == 'fusion':
        pygame.draw.circle(s, (255, 255, 255, 150 if frame == 0 else 230), (25, 25), 22, 1)
        block(s, (7, 9, 2, 2), WHITE); block(s, (41, 34, 2, 2), WHITE)
    return pygame.transform.scale(s, (OUT, OUT))

def main():
    made = []
    for form_name in FORMS:
        for state, frames in {**STATES, **LEGACY_ACTIONS}.items():
            for frame in range(frames):
                render_state = 'attack' if state == 'punch' else state
                img = draw_sprite(form_name, render_state, frame)
                path = f"assets/vegeta_{form_name}_{state}_{frame}.png"
                pygame.image.save(img, path)
                made.append(path)
        pygame.image.save(draw_sprite(form_name, 'idle', 0), f"assets/vegeta_{form_name}.png")
    print(f"Generated {len(made) + len(FORMS)} high-density source-matched Vegeta assets ({OUT}x{OUT})")

if __name__ == '__main__':
    main()
    pygame.quit()
