from PIL import Image
import numpy as np

img = Image.open('assets/goku-base-sprite-sheet.png').convert('RGB')
pixels = np.array(img)
h, w, _ = pixels.shape

# Let's count cyan pixels per row
# Cyan colors: [74, 209, 254], [16, 195, 254]
cyan1 = np.array([74, 209, 254])
cyan2 = np.array([16, 195, 254])

is_cyan = np.all(np.abs(pixels - cyan1) < 25, axis=-1) | np.all(np.abs(pixels - cyan2) < 25, axis=-1)
cyan_count_per_row = np.sum(is_cyan, axis=1)

print("Rows with high density of cyan pixels (divider lines):")
for y in range(h):
    if cyan_count_per_row[y] > w * 0.1: # if more than 10% of the row is cyan
        print(f"Row {y}: cyan count = {cyan_count_per_row[y]}")
