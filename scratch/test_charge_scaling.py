import os
from PIL import Image

def test_charge():
    sheet = Image.open('assets/goku-base-sprite-sheet.png')
    
    # Coordinates of charge_0
    box = (224, 465, 303, 567) # height 102 (from 465 to 567 is 102, size is 80x103)
    crop = sheet.crop(box)
    
    # We want Goku's body to be scaled naturally.
    # Goku's physical body in this crop is between y=48 and y=97 (height 50).
    # In the idle stance, Goku's physical body height is 53, scaled to 72 (scale factor ~1.36).
    # Let's scale the charge crop by 1.36.
    scale = 1.36
    w, h = crop.size
    target_w = int(w * scale)
    target_h = int(h * scale)
    
    scaled = crop.resize((target_w, target_h), Image.Resampling.NEAREST)
    
    # We want to align Goku's feet to y = 79 in the 80x80 canvas.
    # Inside the original crop, Goku's feet are at y_offset = 97 - 465 = 97 (relative to crop top).
    # In the scaled image, the feet are at y_offset_scaled = 97 * scale.
    feet_y_relative = 97 * scale
    
    # Create the 80x80 canvas
    canvas = Image.new('RGBA', (80, 80), (200, 200, 200, 255)) # grey background to see transparency
    
    # Place scaled image
    x_pos = (80 - target_w) // 2
    y_pos = int(79 - feet_y_relative)
    
    # We composite onto the canvas
    # Note: alpha composite might be cut off if y_pos is negative, so we crop/paste appropriately.
    # PIL's paste or alpha_composite handles negative coordinates if we use a mask or do it via paste.
    # Let's use paste with transparent background.
    temp = Image.new('RGBA', (80, 80), (0, 0, 0, 0))
    temp.paste(scaled, (x_pos, y_pos))
    
    canvas.alpha_composite(temp)
    os.makedirs('scratch', exist_ok=True)
    canvas.save('scratch/test_charge_scaled.png')
    print("Saved scratch/test_charge_scaled.png")

if __name__ == '__main__':
    test_charge()
