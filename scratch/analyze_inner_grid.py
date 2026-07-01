from PIL import Image
import numpy as np

img = Image.open('assets/goku-base-sprite-sheet.png').convert('RGBA')
pixels = np.array(img)

# Crop the outer border (exclude top/bottom 10 rows and left/right 10 columns)
inner = pixels[20:-20, 20:-20]
h, w, _ = inner.shape

# Background is [63, 61, 103]
bg_color = np.array([63, 61, 103])
mask = np.all(np.abs(inner[:, :, :3] - bg_color) < 20, axis=-1)

# Non-background pixels
non_transparent = ~mask

col_has_content = np.any(non_transparent, axis=0)
row_has_content = np.any(non_transparent, axis=1)

def find_blocks(has_content):
    blocks = []
    in_block = False
    start = 0
    for i, val in enumerate(has_content):
        if val and not in_block:
            start = i
            in_block = True
        elif not val and in_block:
            blocks.append((start, i - 1))
            in_block = False
    if in_block:
        blocks.append((start, len(has_content) - 1))
    return blocks

cols = find_blocks(col_has_content)
rows = find_blocks(row_has_content)

print(f"Inner region size: {w}x{h}")
print(f"Found {len(cols)} columns of content:")
for c in cols:
    print(c)
print(f"Found {len(rows)} rows of content:")
for r in rows:
    print(r)
