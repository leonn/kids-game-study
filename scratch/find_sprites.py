from PIL import Image
import numpy as np

img = Image.open('assets/goku-base-sprite-sheet.png').convert('RGBA')
pixels = np.array(img)
h, w, _ = pixels.shape

# Background is [63, 61, 103]
bg_color = np.array([63, 61, 103])
# Let's count matching pixels with tolerance
mask = np.all(np.abs(pixels[:, :, :3] - bg_color) < 25, axis=-1)

# Any other background candidates? 
# We saw [74 209 254] (cyan) at the edges.
cyan_color = np.array([74, 209, 254])
mask |= np.all(np.abs(pixels[:, :, :3] - cyan_color) < 25, axis=-1)

# Mark everything else as content
content = ~mask

# Let's find connected components using a simple label sweep
# We can downsample slightly or use label from scipy/ndimage, but since we want to avoid extra dependencies,
# we can use a simple BFS or horizontal projection to find rows and columns of individual sprites.
# Let's check projection of content on rows/columns
row_content = np.any(content, axis=1)
col_content = np.any(content, axis=0)

# Let's find contiguous row intervals and column intervals where content exists
def get_intervals(has_content):
    intervals = []
    in_block = False
    start = 0
    for i, val in enumerate(has_content):
        if val and not in_block:
            start = i
            in_block = True
        elif not val and in_block:
            intervals.append((start, i - 1))
            in_block = False
    if in_block:
        intervals.append((start, len(has_content) - 1))
    return intervals

row_intervals = get_intervals(row_content)
print(f"Row intervals: {row_intervals}")

# For each row interval, find column intervals of sprites
for idx, (r_start, r_end) in enumerate(row_intervals):
    row_strip = content[r_start:r_end+1, :]
    col_content_in_row = np.any(row_strip, axis=0)
    col_intervals = get_intervals(col_content_in_row)
    print(f"Row {idx} ({r_start} to {r_end}): {len(col_intervals)} sprites found. Cols: {col_intervals}")
