from PIL import Image
import numpy as np

img = Image.open('assets/goku-base-sprite-sheet.png').convert('RGB')
pixels = np.array(img)
h, w, _ = pixels.shape

# Goku's skin and orange gi have high red values.
# Let's filter for pixels where r > 120
content = pixels[:, :, 0] > 120

# Let's project content on columns and rows
row_content = np.any(content, axis=1)
col_content = np.any(content, axis=0)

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
print(f"Detected {len(row_intervals)} row intervals of sprites:")
for i, r in enumerate(row_intervals):
    print(f"Row {i}: {r}")

# For each row, find the columns
for i, (r_start, r_end) in enumerate(row_intervals):
    row_strip = content[r_start:r_end+1, :]
    col_content_in_row = np.any(row_strip, axis=0)
    col_intervals = get_intervals(col_content_in_row)
    print(f"Row {i} ({r_start} to {r_end}): {len(col_intervals)} sprites. Cols: {col_intervals}")
