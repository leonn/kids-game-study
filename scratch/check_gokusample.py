from PIL import Image
try:
    img = Image.open('gokusample.png')
    print(f"gokusample.png - Format: {img.format}, Size: {img.size}, Mode: {img.mode}")
except Exception as e:
    print(f"Error opening gokusample.png: {e}")
