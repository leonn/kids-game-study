import numpy as np
from PIL import Image

img = Image.open('assets/goku-base-sprite-sheet.png').convert('RGB')
pixels = np.array(img)
h, w, _ = pixels.shape

# Background is purple [63, 61, 103] and cyan [74, 209, 254], [16, 195, 254]
bg_color = np.array([63, 61, 103])
cyan1 = np.array([74, 209, 254])
cyan2 = np.array([16, 195, 254])

def is_background_pixel(color):
    # Check if a pixel color is background or border
    dist_bg = np.linalg.norm(color - bg_color)
    dist_cyan1 = np.linalg.norm(color - cyan1)
    dist_cyan2 = np.linalg.norm(color - cyan2)
    return dist_bg < 20 or dist_cyan1 < 40 or dist_cyan2 < 40

def expand_bbox(x0, y0, x1, y1):
    # Expand y0 up
    while y0 > 0:
        row_slice = pixels[y0 - 1, x0:x1+1, :3]
        # If the row is not entirely background, we keep expanding
        all_bg = True
        for px in row_slice:
            if not is_background_pixel(px):
                all_bg = False
                break
        if all_bg:
            break
        y0 -= 1
        
    # Expand y1 down
    while y1 < h - 1:
        row_slice = pixels[y1 + 1, x0:x1+1, :3]
        all_bg = True
        for px in row_slice:
            if not is_background_pixel(px):
                all_bg = False
                break
        if all_bg:
            break
        y1 += 1
        
    # Expand x0 left
    while x0 > 0:
        col_slice = pixels[y0:y1+1, x0 - 1, :3]
        all_bg = True
        for px in col_slice:
            if not is_background_pixel(px):
                all_bg = False
                break
        if all_bg:
            break
        x0 -= 1
        
    # Expand x1 right
    while x1 < w - 1:
        col_slice = pixels[y0:y1+1, x1 + 1, :3]
        all_bg = True
        for px in col_slice:
            if not is_background_pixel(px):
                all_bg = False
                break
        if all_bg:
            break
        x1 += 1
        
    return x0, y0, x1, y1

# The mapped frames and their red-channel coordinates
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

print("Running dynamic bounding box expansion...")
for (state, frame), (r_idx, c_idx) in sorted(SPRITE_MAPPING.items()):
    r_start, r_end = ROW_INTERVALS[r_idx]
    c_start, c_end = COL_INTERVALS[r_idx][c_idx]
    
    # Expand from the seed bbox
    x0, y0, x1, y1 = expand_bbox(c_start, r_start, c_end, r_end)
    print(f"('{state}', {frame}) original seed: ({c_start}, {r_start}, {c_end}, {r_end}) -> expanded: ({x0}, {y0}, {x1}, {y1}) size: ({x1 - x0 + 1}x{y1 - y0 + 1})")
