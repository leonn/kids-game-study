"""
Generate simple placeholder PNG assets for the Kraken game using Pillow.
Run this script from the kraken_game folder. If Pillow is not installed, install
it with: pip install pillow
"""
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except Exception:
    print("Pillow is required to generate assets. Install with: pip install pillow")
    raise

out = Path(__file__).parent / "images"
out.mkdir(exist_ok=True)

# ship
w, h = 64, 64
img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.polygon([(32, 6), (8, 52), (56, 52)], fill=(40, 200, 240, 255))
d.ellipse((22, 10, 42, 30), fill=(255, 255, 255, 120))
img.save(out / "ship.png")

# pirate (red square with eye)
img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.rectangle((4, 8, 44, 40), fill=(180, 30, 30, 255))
d.ellipse((30, 16, 36, 22), fill=(255, 255, 255, 255))
img.save(out / "pirate.png")

# treasure (gold coin)
img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.ellipse((4, 4, 28, 28), fill=(255, 215, 0, 255))
img.save(out / "treasure.png")

# iceberg
img = Image.new("RGBA", (64, 48), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.polygon([(8, 40), (56, 40), (32, 4)], fill=(240, 248, 255, 255))
img.save(out / "iceberg.png")

# kraken (purple blob)
img = Image.new("RGBA", (96, 64), (0, 0, 0, 0))
d = ImageDraw.Draw(img)
d.ellipse((8, 8, 88, 56), fill=(80, 0, 80, 255))
d.rectangle((20, 44, 76, 60), fill=(80, 0, 80, 255))
img.save(out / "kraken.png")

print("Generated placeholder images in:", out)
