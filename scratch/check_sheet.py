from PIL import Image
try:
    img = Image.open('assets/goku-base-sprite-sheet.png')
    print(f"Format: {img.format}, Size: {img.size}, Mode: {img.mode}")
except Exception as e:
    print(f"Error opening image: {e}")
