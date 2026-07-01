from PIL import Image
import numpy as np

try:
    img = Image.open('assets/goku-base-sprite-sheet.png')
    # Crop base region
    base_box = (109, 74, 291, 385)
    crop = img.crop(base_box)
    crop.save('scratch/test_base.png')
    print("Saved test_base.png to scratch/")
    
    # Check most common colors in the crop
    pixels = np.array(crop.convert('RGBA')).reshape(-1, 4)
    unique_colors, counts = np.unique(pixels, axis=0, return_counts=True)
    sorted_idx = np.argsort(-counts)
    print("Top 5 colors in base crop:")
    for i in range(min(5, len(unique_colors))):
        print(f"Color: {unique_colors[sorted_idx[i]]}, Count: {counts[sorted_idx[i]]}")
except Exception as e:
    print("Error:", e)
