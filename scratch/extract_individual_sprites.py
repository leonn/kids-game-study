import os
from PIL import Image
import numpy as np

def clean_sprite_bg(crop):
    crop = crop.convert('RGBA')
    pixels = np.array(crop)
    
    # Target background color [63, 61, 103]
    bg_color = np.array([63, 61, 103])
    # Target cyan border colors
    cyan1 = np.array([74, 209, 254])
    cyan2 = np.array([16, 195, 254])
    # Other border colors (e.g., pure black lines at the edge of cells)
    
    # Calculate distance to background/cyan
    dist_bg = np.linalg.norm(pixels[:, :, :3] - bg_color, axis=-1)
    dist_cyan1 = np.linalg.norm(pixels[:, :, :3] - cyan1, axis=-1)
    dist_cyan2 = np.linalg.norm(pixels[:, :, :3] - cyan2, axis=-1)
    
    # Mask of pixels to make transparent
    # Allow small tolerance for shadow variations in background
    mask = (dist_bg < 30) | (dist_cyan1 < 50) | (dist_cyan2 < 50)
    
    # Also key out pixels that are very close to top/bottom edges and are black or blue lines
    h, w, _ = pixels.shape
    for y in range(h):
        for x in range(w):
            if mask[y, x]:
                pixels[y, x] = [0, 0, 0, 0]
            else:
                # If it's a solid black or dark line at the extreme boundary, key it out
                if (y < 2 or y > h - 3 or x < 2 or x > w - 3):
                    r, g, b, a = pixels[y, x]
                    # Key out black cell borders
                    if r < 30 and g < 30 and b < 30:
                        pixels[y, x] = [0, 0, 0, 0]
                    # Key out top light blue/black borders
                    elif b > 200 and r < 100:
                        pixels[y, x] = [0, 0, 0, 0]

    cleaned = Image.fromarray(pixels)
    # Crop to the actual content bounding box
    bbox = cleaned.getbbox()
    if bbox:
        cleaned = cleaned.crop(bbox)
    return cleaned

def main():
    img = Image.open('assets/goku-base-sprite-sheet.png').convert('RGB')
    pixels = np.array(img)
    
    # Filter for Goku's skin and orange gi (r > 120)
    content = pixels[:, :, 0] > 120
    
    row_content = np.any(content, axis=1)
    
    def get_intervals(has_content, min_size=10):
        intervals = []
        in_block = False
        start = 0
        for i, val in enumerate(has_content):
            if val and not in_block:
                start = i
                in_block = True
            elif not val and in_block:
                if i - start >= min_size:
                    intervals.append((start, i - 1))
                in_block = False
        if in_block:
            if len(has_content) - start >= min_size:
                intervals.append((start, len(has_content) - 1))
        return intervals

    row_intervals = get_intervals(row_content)
    os.makedirs('scratch/extracted', exist_ok=True)
    
    print(f"Extracting sprites...")
    for r_idx, (r_start, r_end) in enumerate(row_intervals):
        row_strip = content[r_start:r_end+1, :]
        col_content_in_row = np.any(row_strip, axis=0)
        col_intervals = get_intervals(col_content_in_row)
        
        print(f"Row {r_idx} ({r_start} to {r_end}): {len(col_intervals)} sprites.")
        for c_idx, (c_start, c_end) in enumerate(col_intervals):
            # Crop with a tiny margin around the detected content box
            y0 = max(0, r_start - 2)
            y1 = min(img.height, r_end + 3)
            x0 = max(0, c_start - 2)
            x1 = min(img.width, c_end + 3)
            
            crop = img.crop((x0, y0, x1, y1))
            cleaned = clean_sprite_bg(crop)
            
            # Save the cleaned sprite
            cleaned.save(f"scratch/extracted/row_{r_idx}_col_{c_idx}.png")

if __name__ == '__main__':
    main()
