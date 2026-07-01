from PIL import Image
import numpy as np

img = Image.open('assets/goku-base-sprite-sheet.png').convert('RGBA')
pixels = np.array(img)

# Background color is [63, 61, 103]
bg_color = np.array([63, 61, 103])
# Let's count matching pixels with some tolerance
mask = np.all(np.abs(pixels[:, :, :3] - bg_color) < 10, axis=-1)

# Set matching pixels to transparent
pixels[mask] = [0, 0, 0, 0]
keyed_img = Image.fromarray(pixels)

# Now project non-transparent pixels
alpha = pixels[:, :, 3]
non_transparent = alpha > 0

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

print(f"Keyed out background. Found {len(cols)} column segments and {len(rows)} row segments.")
print("Column segments (first 10):", cols[:10])
print("Row segments (first 10):", rows[:10])

# Let's save the keyed image so we can inspect or use it if needed
keyed_img.save('scratch/goku_base_keyed.png')
print("Saved keyed sprite sheet to scratch/goku_base_keyed.png")
