"""Profile story image (not tied to a video).

Usage: python3 pipeline/make_story.py stories/<slug>.jpg <mood> "<line 1>" ["<line 2>" ...]
mood: xursand | charchagan | hayron | jahli_chiqqan
Yellow background, big Robotjon, short text. 1080x1920 JPEG for Instagram stories.
"""
import os, sys
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out, mood, lines = sys.argv[1], sys.argv[2], sys.argv[3:]
W, H = 1080, 1920
def mont(size, w="Bold"):
    f = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf", size)
    f.set_variation_by_name(w); return f
im = Image.new("RGB", (W, H), (255, 196, 0)); d = ImageDraw.Draw(im)
r = Image.open(f"{ROOT}/assets/Robotjon_{mood}.png").convert("RGB").resize((640, 640), Image.LANCZOS)
mask = Image.new("L", (2560, 2560), 0); ImageDraw.Draw(mask).ellipse((0, 0, 2559, 2559), fill=255)
im.paste(r, ((W-640)//2, 330), mask.resize((640, 640), Image.LANCZOS))
f = mont(68); y = 1080
for ln in lines:
    # wrap long lines
    words, cur, rows = ln.split(), "", []
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) > 920 and cur: rows.append(cur); cur = w
        else: cur = t
    rows.append(cur)
    for row in rows:
        d.text((W/2, y), row, font=f, fill=(20, 20, 20), anchor="mm"); y += 92
    y += 30
d.text((W/2, 1760), "@robotjon_chat", font=mont(40, "SemiBold"), fill=(60, 60, 60), anchor="mm")
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
im.save(out, quality=90)
print(out)
