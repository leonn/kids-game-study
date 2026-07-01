import numpy as np
from PIL import Image

img = Image.open('scratch/extracted/row_6_col_3.png')
pixels = np.array(img)
h, w, _ = pixels.shape

# Print color profile of the vertical center of the sprite to locate the head/feet
cx = w // 2
print(f"Sprite size: {w}x{h}")
print("Vertical center line pixel colors (y, color, alpha):")

# Let's search for the first row containing black hair
# Goku's hair is black (r < 30, g < 30, b < 30, alpha > 100)
hair_y0 = -1
for y in range(h):
    for x in range(w):
        r, g, b, a = pixels[y, x]
        if a > 100 and r < 30 and g < 30 and b < 30:
            hair_y0 = y
            break
    if hair_y0 != -1:
        break

# Let's search for the lowest row containing Goku's boots/feet (blue/red/skin)
feet_y1 = -1
for y in range(h - 1, -1, -1):
    for x in range(w):
        r, g, b, a = pixels[y, x]
        # Feet are blue (b > 150, r < 100) or red/dark orange
        if a > 100 and ((b > 150 and r < 100) or (r > 150 and g < 80 and b < 80)):
            feet_y1 = y
            break
    if feet_y1 != -1:
        break

print(f"Detected physical Goku body boundaries inside the charging crop:")
print(f"Top of hair (y0): {hair_y0}")
print(f"Bottom of feet (y1): {feet_y1}")
print(f"Physical body height: {feet_y1 - hair_y0 + 1}")
