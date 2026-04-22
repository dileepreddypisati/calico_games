# =============================================================
#  Run this ONCE to generate eye_open.png and eye_closed.png
#  No external images needed — draws them with PIL
#  Usage:  python generate_eye_icons.py
# =============================================================

from PIL import Image, ImageDraw
import math

SIZE = 40   # icon size in pixels

def make_eye_open(path):
    img  = Image.new("RGBA", (SIZE, SIZE), (0,0,0,0))
    draw = ImageDraw.Draw(img)
    cx, cy = SIZE//2, SIZE//2
    # Outer eye shape (white outline)
    pts = []
    for i in range(100):
        a = math.pi * i / 99          # 0 → π (top arc)
        pts.append((cx + 16*math.cos(a - math.pi/2 + math.pi/2),
                    cy + 8*math.sin(a  - math.pi/2 + math.pi/2)))

    # Draw eye outline as two arcs (upper + lower)
    draw.ellipse([cx-16, cy-8, cx+16, cy+8], outline=(30,30,30,220), width=2)
    # Iris
    draw.ellipse([cx-7, cy-7, cx+7, cy+7], fill=(30,30,30,220))
    # Pupil highlight
    draw.ellipse([cx-3, cy-3, cx+3, cy+3], fill=(255,255,255,200))
    img.save(path)
    print(f"Saved {path}")

def make_eye_closed(path):
    img  = Image.new("RGBA", (SIZE, SIZE), (0,0,0,0))
    draw = ImageDraw.Draw(img)
    cx, cy = SIZE//2, SIZE//2
    # Closed eye = a straight horizontal line with a slight upper arc
    draw.arc([cx-16, cy-8, cx+16, cy+8], start=200, end=340,
             fill=(30,30,30,220), width=2)
    # Lashes (3 short lines below)
    for offset in [-10, 0, 10]:
        draw.line([cx+offset, cy+4, cx+offset, cy+9],
                  fill=(30,30,30,200), width=2)
    img.save(path)
    print(f"Saved {path}")

make_eye_open("eye_open.png")
make_eye_closed("eye_closed.png")
print("Done! Both icons generated.")
