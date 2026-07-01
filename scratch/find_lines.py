from PIL import Image
import numpy as np

img = Image.open('assets/goku-base-sprite-sheet.png').convert('RGB')
pixels = np.array(img)
height, width, _ = pixels.shape

# Let's find columns where all/almost all pixels are equal to a single color (like grey/black/white)
# or where there is no vertical variance.
vertical_var = np.var(pixels, axis=0).mean(axis=-1)
horizontal_var = np.var(pixels, axis=1).mean(axis=-1)

# Find columns/rows with very low variance (potential gridlines)
low_var_cols = np.where(vertical_var < 5.0)[0]
low_var_rows = np.where(horizontal_var < 5.0)[0]

print("Low variance columns (first 50):", list(low_var_cols[:50]))
print("Low variance rows (first 50):", list(low_var_rows[:50]))

# Let's count different colors in a small 50x50 block in the corner
sub = pixels[0:50, 0:50]
colors, counts = np.unique(sub.reshape(-1, 3), axis=0, return_counts=True)
print("Unique colors in top-left 50x50 block:")
for c, cnt in zip(colors, counts):
    if cnt > 10:
        print(f"Color: {c}, count: {cnt}")
