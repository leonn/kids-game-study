from PIL import Image
import numpy as np
img = Image.open('assets/goku-base-sprite-sheet.png').convert('RGBA')
pixels = np.array(img)

# Print unique colors at corners to find background color candidates
corners = [pixels[0, 0], pixels[0, -1], pixels[-1, 0], pixels[-1, -1]]
print("Corner pixel colors:", corners)

# Find most common color in the image
flat_pixels = pixels.reshape(-1, 4)
unique_colors, counts = np.unique(flat_pixels, axis=0, return_counts=True)
sorted_idx = np.argsort(-counts)
print("Top 5 most common colors (RGB, Alpha) and counts:")
for i in range(min(5, len(unique_colors))):
    print(f"Color: {unique_colors[sorted_idx[i]]}, Count: {counts[sorted_idx[i]]}")
