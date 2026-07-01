from PIL import Image
try:
    img = Image.open('/Users/leonn/.hermes/images/clip_20260524_215853_1.png')
    print(f"clip_20260524_215853_1.png - Size: {img.size}")
except Exception as e:
    print(f"Error: {e}")
