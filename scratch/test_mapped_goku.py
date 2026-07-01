import os
from PIL import Image
import numpy as np

# Coordinates of selected sprites in assets/goku-base-sprite-sheet.png
# Format: (row_index, col_index)
SPRITE_MAPPING = {
    ('idle', 0): (1, 0),
    ('idle', 1): (1, 1),
    ('charge', 0): (6, 3),
    ('charge', 1): (6, 4),
    ('attack', 0): (4, 1),
    ('punch', 0): (4, 2),
    ('kick', 0): (3, 6),
    ('damage', 0): (3, 8),
    ('defense', 0): (3, 2),
    ('fusion', 0): (8, 2),
    ('fusion', 1): (8, 4),
}

# The row and column intervals from find_goku_by_red.py
ROW_INTERVALS = [
    (38, 78),     # Row 0
    (122, 153),   # Row 1
    (192, 242),   # Row 2
    (267, 309),   # Row 3
    (337, 374),   # Row 4
    (398, 443),   # Row 5
    (465, 567),   # Row 6
    (605, 693),   # Row 7
    (716, 785),   # Row 8
    (914, 1067),  # Row 9
]

COL_INTERVALS = {
    1: [(63, 83), (101, 126), (143, 170), (185, 199), (214, 233), (259, 278), (293, 307), (320, 341), (363, 382), (398, 412), (422, 452)],
    3: [(67, 90), (117, 139), (166, 184), (207, 230), (248, 262), (281, 308), (327, 353), (380, 413), (437, 467), (478, 506), (535, 544), (547, 560)],
    4: [(65, 88), (118, 140), (170, 195), (215, 253), (264, 298), (326, 362), (376, 409), (424, 447), (473, 510), (529, 552), (579, 605), (617, 661), (677, 705)],
    6: [(66, 86), (112, 135), (150, 202), (224, 303), (322, 409), (432, 511), (528, 542), (562, 586), (604, 627), (641, 671), (683, 698), (720, 749), (769, 810), (837, 882), (910, 955)],
    8: [(58, 86), (95, 104), (108, 142), (146, 155), (163, 219), (231, 277), (295, 338), (350, 375), (397, 420), (441, 483), (493, 538), (557, 599), (609, 654)],
}

OUT = 80

def clean_sprite_bg(crop):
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
    
    # Mask background and borders with a tolerance
    mask = (dist_bg < 30) | (dist_cyan1 < 50) | (dist_cyan2 < 50)
    
    # Apply mask
    pixels[mask] = [0, 0, 0, 0]
    
    # Key out black cell borders at extreme boundaries
    h, w, _ = pixels.shape
    for y in range(h):
        for x in range(w):
            if pixels[y, x, 3] > 0:
                # If it's a solid black line within 2px of edges, key it out
                if (y < 2 or y > h - 3 or x < 2 or x > w - 3):
                    r, g, b, a = pixels[y, x]
                    if r < 30 and g < 30 and b < 30:
                        pixels[y, x] = [0, 0, 0, 0]
                    elif b > 200 and r < 100:
                        pixels[y, x] = [0, 0, 0, 0]

    cleaned = Image.fromarray(pixels)
    bbox = cleaned.getbbox()
    return cleaned.crop(bbox) if bbox else cleaned

def fit_to_game(sprite, target_h=72):
    # Fit the cleaned sprite to the target 80x80 canvas, bottom aligned
    # We use target_h slightly less than 80 to avoid clipping and keep scale natural
    # If the sprite has an aura, its height might be taller than Goku himself, so target_h should fit it.
    w, h = sprite.size
    
    # Maintain aspect ratio
    scale_factor = target_h / h
    target_w = int(w * scale_factor)
    if target_w > 78:
        target_w = 78
        scale_factor = target_w / w
        target_h = int(h * scale_factor)
        
    scaled = sprite.resize((target_w, target_h), Image.Resampling.NEAREST)
    
    # Create empty 80x80 transparent canvas
    canvas = Image.new('RGBA', (OUT, OUT), (0, 0, 0, 0))
    # Center horizontally, place at bottom-most baseline
    x_pos = (OUT - target_w) // 2
    y_pos = OUT - target_h
    canvas.alpha_composite(scaled, (x_pos, y_pos))
    return canvas

def floor_align(img, target_bottom=79):
    # Align the lowest non-transparent pixel of the sprite to target_bottom (y=79)
    bbox = img.getbbox()
    if not bbox:
        return img
    
    dx = 0
    # Keep within horizontal bounds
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

def main():
    img = Image.open('assets/goku-base-sprite-sheet.png')
    os.makedirs('scratch/mapped_goku', exist_ok=True)
    
    print("Processing mapped sprites...")
    for (state, frame), (r_idx, c_idx) in SPRITE_MAPPING.items():
        r_start, r_end = ROW_INTERVALS[r_idx]
        c_start, c_end = COL_INTERVALS[r_idx][c_idx]
        
        # Add a tiny margin for safety
        y0 = max(0, r_start - 2)
        y1 = min(img.height, r_end + 3)
        x0 = max(0, c_start - 2)
        x1 = min(img.width, c_end + 3)
        
        crop = img.crop((x0, y0, x1, y1))
        cleaned = clean_sprite_bg(crop)
        
        # Set target height based on sprite type
        # For idle, attack, damage, defense, charge, fusion, we can use 72px as baseline
        target_h = 72
        if state == 'charge':
            target_h = 76 # allow charging aura to be slightly taller
            
        fitted = fit_to_game(cleaned, target_h=target_h)
        aligned = floor_align(fitted)
        
        # Save output
        filename = f"scratch/mapped_goku/goku_base_{state}_{frame}.png"
        aligned.save(filename)
        print(f"Saved {filename} (original size: {cleaned.size})")

if __name__ == '__main__':
    main()
