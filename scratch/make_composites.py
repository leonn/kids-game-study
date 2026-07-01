import os
from PIL import Image

def main():
    extracted_dir = 'scratch/extracted'
    files = os.listdir(extracted_dir)
    
    # Group files by row
    rows = {}
    for f in files:
        if f.startswith('row_') and f.endswith('.png'):
            parts = f[:-4].split('_')
            r_idx = int(parts[1])
            c_idx = int(parts[3])
            if r_idx not in rows:
                rows[r_idx] = []
            rows[r_idx].append((c_idx, f))
            
    # Create composite for each row
    for r_idx in sorted(rows.keys()):
        row_sprites = sorted(rows[r_idx])
        images = []
        max_h = 0
        total_w = 0
        
        for c_idx, f in row_sprites:
            img = Image.open(os.path.join(extracted_dir, f))
            images.append(img)
            max_h = max(max_h, img.height)
            total_w += img.width + 10 # add spacing
            
        # Draw on a light grey background to see transparency
        composite = Image.new('RGBA', (total_w + 10, max_h + 20), (200, 200, 200, 255))
        x_offset = 10
        for img in images:
            # Center vertically
            y_offset = 10 + (max_h - img.height) // 2
            # Alpha composite onto background
            composite.alpha_composite(img, (x_offset, y_offset))
            x_offset += img.width + 10
            
        composite_path = f"scratch/row_{r_idx}_composite.png"
        composite.save(composite_path)
        print(f"Saved {composite_path} with {len(images)} sprites.")

if __name__ == '__main__':
    main()
