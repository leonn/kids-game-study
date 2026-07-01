from PIL import Image
import numpy as np

img = Image.open('assets/goku-base-sprite-sheet.png').convert('RGB')
pixels = np.array(img)
h, w, _ = pixels.shape

# Let's downsample by 20x20 blocks
block_size = 20
dh = h // block_size
dw = w // block_size

# Background color is [63, 61, 103]
bg_color = np.array([63, 61, 103])

ascii_grid = []
for y in range(dh):
    row_chars = []
    for x in range(dw):
        block = pixels[y*block_size:(y+1)*block_size, x*block_size:(x+1)*block_size]
        # Count non-background pixels in this block
        # Non-background is where the color is NOT close to the background color [63, 61, 103]
        diffs = np.abs(block - bg_color)
        non_bg_mask = np.any(diffs >= 25, axis=-1)
        non_bg_count = np.sum(non_bg_mask)
        
        # If there's content, print '#', otherwise '.'
        if non_bg_count > (block_size * block_size * 0.05):
            row_chars.append('#')
        else:
            row_chars.append('.')
    ascii_grid.append("".join(row_chars))

print("Downsampled ASCII view of assets/goku-base-sprite-sheet.png:")
for row in ascii_grid:
    print(row)
