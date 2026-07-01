import os
from PIL import Image, ImageDraw, ImageEnhance
import numpy as np

# Goku transformation assets from the user's full reference sheet.
# Each game form uses its matching reference sprite crop, cleaned to transparent
# background, nearest-neighbor fit into the original 80x80 game canvas, and
# bottom-aligned so feet sit on the same floor baseline as the other characters.

OUT = 80
REFERENCE = '/Users/leonn/.hermes/images/clip_20260524_215853_1.png'
ASSETS = 'assets'

# Bboxes are detected from the provided sheet and fixed here for reproducibility.
# Mapping chosen for current game forms: base, ssj, ssj2, ssj3, ssj4, god, blue.
FORM_CROPS = {
    'base': (109, 74, 291, 385),       # top-left classic black hair/orange gi
    'god': (367, 74, 551, 385),        # red hair / red-purple gi
    'ssj': (639, 63, 798, 385),        # pale-gold super saiyan
    'ssj2': (1740, 63, 1904, 385),     # sharper gold hair / orange gi
    'ssj3': (1972, 38, 2182, 385),     # long gold hair + halo
    'blue': (1401, 628, 1560, 949),    # cyan/blue hair
    'ssj4': (1314, 1205, 1513, 1524),  # black hair/red fur/yellow pants
}

AURA_COLORS = {
    'base': (95, 170, 255, 110),
    'ssj': (255, 220, 40, 120),
    'ssj2': (255, 235, 80, 135),
    'ssj3': (255, 235, 80, 135),
    'ssj4': (220, 0, 55, 120),
    'god': (255, 40, 75, 120),
    'blue': (40, 220, 255, 135),
}

STATES = {'idle': 2, 'attack': 1, 'damage': 1, 'fusion': 2, 'defense': 1, 'charge': 2}
LEGACY_ACTIONS = {'punch': 1, 'kick': 1}


def is_background(r, g, b, a):
    return a == 0 or (r > 244 and g > 244 and b > 244)


def clean_crop(crop):
    crop = crop.convert('RGBA')
    px = crop.load()
    for y in range(crop.height):
        for x in range(crop.width):
            r, g, b, a = px[x, y]
            if is_background(r, g, b, a):
                px[x, y] = (0, 0, 0, 0)
            else:
                # Keep strong sprite pixels opaque and snap near-black outlines.
                if (r + g + b) / 3 < 45:
                    px[x, y] = (6, 6, 8, 255)
                else:
                    px[x, y] = (r, g, b, 255)
    bbox = crop.getbbox()
    return crop.crop(bbox) if bbox else crop


def fit_to_game(sprite, target_h=76):
    # Reference sprites have a little white/AA fringe; fit slightly under full height
    # so hair/feet don't clip and the floor baseline is consistent.
    target_w = round(sprite.width * target_h / sprite.height)
    if target_w > 78:
        target_w = 78
        target_h = round(sprite.height * target_w / sprite.width)
    scaled = sprite.resize((target_w, target_h), Image.Resampling.NEAREST)
    out = Image.new('RGBA', (OUT, OUT), (0, 0, 0, 0))
    out.alpha_composite(scaled, ((OUT - target_w) // 2, OUT - 1 - target_h))
    return out


def reference_form(form):
    ref = Image.open(REFERENCE).convert('RGBA')
    return fit_to_game(clean_crop(ref.crop(FORM_CROPS[form])))


def add_lower_ssj4_eye_line(img):
    # Keep user's earlier correction: red outline only on lower eyelid.
    px = img.load()
    for y in range(20, 38):
        for x in range(30, 52):
            r, g, b, a = px[x, y]
            if a and r > 110 and g < 90 and b < 90:
                # Put a tiny lower red line near the visible face/eye area.
                for dx in range(4):
                    if 0 <= x + dx < OUT and 0 <= y + 3 < OUT:
                        px[x + dx, y + 3] = (230, 0, 0, 255)
                return img
    return img


def add_aura(img, form, state, frame):
    if state not in ('charge', 'fusion'):
        return img
    out = Image.new('RGBA', (OUT, OUT), (0, 0, 0, 0))
    p = out.load()
    color = AURA_COLORS[form]
    # Pixel aura stays inside 80x80 and does not move the foot baseline.
    for i in range(8, 74, 2):
        wob = (frame * 3 + i // 6) % 4
        pts = [(9 + wob, i), (70 - wob, i), (i, 5 + wob), (i, 76 - wob)]
        for x, y in pts:
            if 0 <= x < OUT and 0 <= y < OUT:
                p[x, y] = color
    out.alpha_composite(img)
    return out


def floor_align(img, target_bottom=79):
    bbox = img.getbbox()
    if not bbox:
        return img
    dx = 0
    if bbox[0] < 1:
        dx = 1 - bbox[0]
    elif bbox[2] > OUT - 1:
        dx = (OUT - 1) - bbox[2]
    dy = target_bottom - bbox[3]
    if dx == 0 and dy == 0:
        return img
    out = Image.new('RGBA', (OUT, OUT), (0, 0, 0, 0))
    out.alpha_composite(img, (dx, dy))
    return out


def shift_region(img, y0, y1, dx=0, dy=0, x0=0, x1=OUT):
    out = img.copy()
    region = img.crop((x0, y0, x1, y1))
    ImageDraw.Draw(out).rectangle((x0, y0, x1, y1), fill=(0, 0, 0, 0))
    out.alpha_composite(region, (x0 + dx, y0 + dy))
    return out


def lean_sprite(img, top_dx=0, mid_dx=0):
    # Row-shift upper body while keeping feet planted on the floor.
    out = Image.new('RGBA', (OUT, OUT), (0, 0, 0, 0))
    for y in range(OUT):
        if y < 34:
            dx = top_dx
        elif y < 56:
            dx = mid_dx
        else:
            dx = 0
        row = img.crop((0, y, OUT, y + 1))
        out.alpha_composite(row, (dx, y))
    return floor_align(out)


def draw_px_rect(img, box, fill, outline=(6, 6, 8, 255)):
    d = ImageDraw.Draw(img)
    x0, y0, x1, y1 = box
    d.rectangle((x0 - 1, y0 - 1, x1 + 1, y1 + 1), fill=outline)
    d.rectangle(box, fill=fill)
    return img


def variant(img, state, frame):
    if state == 'idle' and frame == 1:
        # Breathing frame: head/chest rise by 1px, feet stay planted.
        out = shift_region(img, 3, 55, dy=-1)
        return floor_align(ImageEnhance.Brightness(out).enhance(1.04))
    if state in ('attack', 'punch'):
        # Punch frame: lean into the hit and extend a chunky ref-style fist.
        out = lean_sprite(img, top_dx=4, mid_dx=2)
        draw_px_rect(out, (57, 34, 66, 42), (245, 225, 205, 255))
        draw_px_rect(out, (49, 36, 58, 41), (245, 155, 95, 255))
        draw_px_rect(out, (45, 37, 50, 43), (35, 85, 220, 255))
        ImageDraw.Draw(out).line((67, 36, 74, 33), fill=(255, 235, 120, 180), width=2)
        return floor_align(out)
    if state == 'kick':
        # Kick frame: torso leans back; one boot/leg extends forward.
        out = lean_sprite(img, top_dx=-2, mid_dx=-1)
        draw_px_rect(out, (53, 57, 69, 63), (235, 80, 35, 255))
        draw_px_rect(out, (66, 56, 76, 63), (30, 70, 190, 255))
        ImageDraw.Draw(out).line((70, 54, 78, 51), fill=(255, 235, 120, 160), width=2)
        return floor_align(out)
    if state == 'damage':
        # Damage frame: recoil backward/down with a red hit flash.
        out = lean_sprite(img, top_dx=-5, mid_dx=-3)
        px = out.load()
        for y in range(OUT):
            for x in range(OUT):
                r, g, b, a = px[x, y]
                if a and (x + y) % 9 == 0:
                    px[x, y] = (min(255, r + 35), max(0, g - 20), max(0, b - 20), a)
        d = ImageDraw.Draw(out)
        d.line((18, 24, 10, 18), fill=(255, 40, 40, 210), width=2)
        d.line((20, 32, 11, 34), fill=(255, 220, 60, 180), width=1)
        return floor_align(out)
    if state == 'defense':
        # Guard frame: hunch forward and raise two blue wrist blocks in front.
        out = lean_sprite(img, top_dx=1, mid_dx=0)
        draw_px_rect(out, (33, 30, 40, 40), (35, 85, 220, 255))
        draw_px_rect(out, (43, 31, 50, 41), (35, 85, 220, 255))
        return floor_align(out)
    return floor_align(img)


# Base Goku Sprite Sheet configuration and mapping
BASE_SHEET = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets', 'goku-base-sprite-sheet.png')

BASE_SPRITE_BOXES = {
    ('attack', 0): (107, 327, 151, 374),
    ('charge', 0): (224, 465, 303, 567),
    ('charge', 1): (322, 465, 409, 567),
    ('damage', 0): (427, 267, 468, 309),
    ('defense', 0): (158, 256, 188, 309),
    ('fusion', 0): (107, 716, 142, 785),
    ('fusion', 1): (163, 716, 219, 785),
    ('idle', 0): (59, 107, 89, 159),
    ('idle', 1): (98, 109, 128, 159),
    ('kick', 0): (320, 266, 360, 309),
    ('punch', 0): (159, 328, 203, 374),
}

def clean_base_sprite_bg(crop):
    crop = crop.convert('RGBA')
    pixels = np.array(crop)
    
    # Target background color [63, 61, 103]
    bg_color = np.array([63, 61, 103])
    # Target cyan border colors
    cyan1 = np.array([74, 209, 254])
    cyan2 = np.array([16, 195, 254])
    
    dist_bg = np.linalg.norm(pixels[:, :, :3] - bg_color, axis=-1)
    dist_cyan1 = np.linalg.norm(pixels[:, :, :3] - cyan1, axis=-1)
    dist_cyan2 = np.linalg.norm(pixels[:, :, :3] - cyan2, axis=-1)
    
    mask = (dist_bg < 30) | (dist_cyan1 < 50) | (dist_cyan2 < 50)
    pixels[mask] = [0, 0, 0, 0]
    
    h, w, _ = pixels.shape
    for y in range(h):
        for x in range(w):
            if pixels[y, x, 3] > 0:
                if (y < 2 or y > h - 3 or x < 2 or x > w - 3):
                    r, g, b, a = pixels[y, x]
                    if r < 30 and g < 30 and b < 30:
                        pixels[y, x] = [0, 0, 0, 0]
                    elif b > 200 and r < 100:
                        pixels[y, x] = [0, 0, 0, 0]
                        
    cleaned = Image.fromarray(pixels)
    bbox = cleaned.getbbox()
    return cleaned.crop(bbox) if bbox else cleaned

def fit_base_to_game(sprite, target_h=72):
    w, h = sprite.size
    scale_factor = target_h / h
    target_w = int(w * scale_factor)
    if target_w > 78:
        target_w = 78
        scale_factor = target_w / w
        target_h = int(h * scale_factor)
        
    scaled = sprite.resize((target_w, target_h), Image.Resampling.NEAREST)
    canvas = Image.new('RGBA', (OUT, OUT), (0, 0, 0, 0))
    canvas.alpha_composite(scaled, ((OUT - target_w) // 2, OUT - target_h))
    return canvas

def floor_align_base(img, target_bottom=79):
    bbox = img.getbbox()
    if not bbox:
        return img
    dx = 0
    if bbox[0] < 1:
        dx = 1 - bbox[0]
    elif bbox[2] > OUT - 1:
        dx = (OUT - 1) - bbox[2]
    dy = target_bottom - bbox[3]
    if dx == 0 and dy == 0:
        return img
    out = Image.new('RGBA', (OUT, OUT), (0, 0, 0, 0))
    out.alpha_composite(img, (dx, dy))
    return out

def draw_base_sprite(state, frame):
    sheet = Image.open(BASE_SHEET)
    box = BASE_SPRITE_BOXES.get((state, frame), (59, 107, 89, 159))
    crop = sheet.crop(box)
    cleaned = clean_base_sprite_bg(crop)
    
    if state == 'charge':
        # Scale by 1.36 to match Goku's body size in idle/attack
        scale = 1.36
        w, h = cleaned.size
        target_w = int(w * scale)
        target_h = int(h * scale)
        scaled = cleaned.resize((target_w, target_h), Image.Resampling.NEAREST)
        
        # Goku's feet in original crop are at y_offset = 97 (relative to crop top y = 465)
        feet_y_relative = 97 * scale
        
        canvas = Image.new('RGBA', (OUT, OUT), (0, 0, 0, 0))
        x_pos = (OUT - target_w) // 2
        y_pos = int(79 - feet_y_relative)
        
        # Paste scaled image (which may have negative y_pos)
        temp = Image.new('RGBA', (OUT, OUT), (0, 0, 0, 0))
        temp.paste(scaled, (x_pos, y_pos))
        canvas.alpha_composite(temp)
        return canvas
        
    target_h = 72
    fitted = fit_base_to_game(cleaned, target_h=target_h)
    return floor_align_base(fitted)

def draw_sprite(form, state, frame):
    img = reference_form(form)
    if form == 'ssj4':
        img = add_lower_ssj4_eye_line(img)
    img = variant(img, state, frame)
    img = add_aura(img, form, state, frame)
    return img

def main():
    os.makedirs(ASSETS, exist_ok=True)
    made = []
    for form in FORM_CROPS:
        for state, frames in {**STATES, **LEGACY_ACTIONS}.items():
            render_state = 'attack' if state == 'punch' else state
            for frame in range(frames):
                if form == 'base':
                    img = draw_base_sprite(state, frame)
                else:
                    img = draw_sprite(form, render_state, frame)
                path = os.path.join(ASSETS, f'goku_{form}_{state}_{frame}.png')
                img.save(path)
                made.append(path)
        if form == 'base':
            draw_base_sprite('idle', 0).save(os.path.join(ASSETS, f'goku_{form}.png'))
        else:
            draw_sprite(form, 'idle', 0).save(os.path.join(ASSETS, f'goku_{form}.png'))
    print(f'Generated {len(made) + len(FORM_CROPS)} reference-sheet Goku assets ({OUT}x{OUT})')


if __name__ == '__main__':
    main()
