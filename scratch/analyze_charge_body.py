import numpy as np
from PIL import Image

img = Image.open('assets/goku-base-sprite-sheet.png').convert('RGB')
pixels = np.array(img)

# Charging frames coordinates (x0, y0, x1, y1)
charge_boxes = {
    0: (224, 465, 303, 567),
    1: (322, 465, 409, 567)
}

# Red-channel threshold for Goku's body
# Skin and gi have r > 120
for idx, box in charge_boxes.items():
    x0, y0, x1, y1 = box
    crop = pixels[y0:y1+1, x0:x1+1]
    
    # Mask of Goku's body pixels (skin and orange)
    body_mask = crop[:, :, 0] > 120
    
    # Find bounding box of body pixels inside the crop
    rows = np.any(body_mask, axis=1)
    cols = np.any(body_mask, axis=0)
    
    if np.any(rows) and np.any(cols):
        r_indices = np.where(rows)[0]
        c_indices = np.where(cols)[0]
        body_y0 = y0 + r_indices[0]
        body_y1 = y0 + r_indices[-1]
        body_x0 = x0 + c_indices[0]
        body_x1 = x0 + c_indices[-1]
        
        print(f"Charge {idx} full box: {box} (size {x1-x0+1}x{y1-y0+1})")
        print(f"Charge {idx} body box: ({body_x0}, {body_y0}, {body_x1}, {body_y1}) (size {body_x1-body_x0+1}x{body_y1-body_y0+1})")
    else:
        print(f"Charge {idx} body not found!")
