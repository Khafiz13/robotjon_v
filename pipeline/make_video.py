"""Robotjon chat-video renderer.

Usage:  python3 pipeline/make_video.py episodes/<slug>
The episode folder must hold script.json and intro.wav (ElevenLabs Davronbek take).
Output: episodes/<slug>/video.mp4  (1080x1920, 30 fps, no music)
"""
import os, sys, json, wave, subprocess, shutil
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = os.path.abspath(sys.argv[1])
A = os.path.join(ROOT, "assets")
S = json.load(open(os.path.join(EP, "script.json"), encoding="utf-8"))
TITLE, P, SCENES, CTA, INTRO = S["title"], S["people"], S["scenes"], S["cta"], S["intro_card"]
FR = os.path.join(EP, "frames"); shutil.rmtree(FR, ignore_errors=True); os.makedirs(FR)

W, H = 1080, 1920
def mont(size, w="SemiBold"):
    f = ImageFont.truetype("/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf", size)
    f.set_variation_by_name(w); return f
def inter(size, w="Regular"):
    return ImageFont.truetype(f"/usr/share/fonts/opentype/inter/Inter-{w}.otf", size)
F_TITLE = mont(78, "SemiBold"); F_NAME = inter(30, "Medium"); F_MSG = inter(40, "Regular")
F_CARD = inter(56, "Regular"); F_SYS = inter(30, "Regular")
BAND_Y0, BAND_Y1 = 640, 1300
BAND = (33, 33, 33); PILL = (46, 46, 46); GREY = (140, 140, 140); YEL = (255, 196, 0)
LINE_H, GAP = 66, 14

def avatar(who, mood, size):
    if who == "R":
        im = Image.open(f"{A}/Robotjon_{mood or 'xursand'}.png").convert("RGB")
    else:
        key = P[who].get("avatar", who)
        p = f"{A}/people/{key}.png"
        if os.path.exists(p):
            im = Image.open(p).convert("RGB")
        else:
            im = Image.new("RGB", (size, size), tuple(P[who].get("color", (110, 110, 160))))
            ImageDraw.Draw(im).text((size/2, size/2), P[who]["name"][0], font=inter(int(size*.5), "SemiBold"), fill="white", anchor="mm")
    im = im.resize((size, size), Image.LANCZOS)
    m = Image.new("L", (size*4, size*4), 0); ImageDraw.Draw(m).ellipse((0, 0, size*4-1, size*4-1), fill=255)
    return im, m.resize((size, size), Image.LANCZOS)

def base():
    im = Image.new("RGB", (W, H), (0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((W/2, 470), TITLE[0], font=F_TITLE, fill="white", anchor="mm")
    d.text((W/2, 560), TITLE[1], font=F_TITLE, fill="white", anchor="mm")
    d.rectangle((0, BAND_Y0, W, BAND_Y1), fill=BAND)
    return im

def top_y(nlines):
    return (BAND_Y0 + BAND_Y1) // 2 - (44 + nlines * (LINE_H + GAP)) // 2

def draw_msg(who, time, lines, mood, n, role=None):
    im = base(); d = ImageDraw.Draw(im); y0 = top_y(len(lines))
    a, m = avatar(who, mood, 104); im.paste(a, (56, y0 + 4), m)
    x = 186; nm = P[who]["name"]
    d.text((x, y0), nm, font=F_NAME, fill=YEL if who == "R" else (170, 170, 170))
    d.text((x + d.textlength(nm, font=F_NAME), y0), f" · {role or P[who]['role']}   {time}", font=F_NAME, fill=GREY)
    y = y0 + 44
    for ln in lines[:n]:
        tw = d.textlength(ln, font=F_MSG)
        d.rounded_rectangle((x, y, x + tw + 36, y + LINE_H), radius=12, fill=PILL)
        d.text((x + 18, y + LINE_H/2), ln, font=F_MSG, fill="white", anchor="lm")
        y += LINE_H + GAP
    return im

def draw_typing(who, time, mood, nlines, phase):
    im = draw_msg(who, time, [" "] * nlines, mood, 0); d = ImageDraw.Draw(im)
    y = top_y(nlines) + 44; x = 186
    d.rounded_rectangle((x, y, x + 130, y + LINE_H), radius=12, fill=PILL)
    for i in range(3):
        c = 235 if i == phase else 120; cx = x + 35 + i*30; cy = y + LINE_H/2
        d.ellipse((cx-8, cy-8, cx+8, cy+8), fill=(c, c, c))
    return im

def emoji_img(ch, size):
    f = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", 109)
    im = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True)
    return im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)

def draw_punch(sc, count, zoom):
    who, t, lines, mood = sc["who"], sc["time"], sc["lines"], sc.get("mood")
    im = draw_msg(who, t, lines, mood, len(lines), sc.get("role")); d = ImageDraw.Draw(im)
    y = top_y(len(lines)) + 44 + len(lines) * (LINE_H + GAP); x = 186
    d.rounded_rectangle((x, y, x + 130, y + 52), radius=26, fill=(52, 52, 52), outline=(90, 90, 90), width=2)
    e = emoji_img("\U0001F602", 34); im.paste(e, (x + 16, y + 9), e)
    d.text((x + 62, y + 26), str(count), font=inter(30, "Medium"), fill="white", anchor="lm")
    if zoom != 1.0:
        w2, h2 = int(W*zoom), int(H*zoom); big = im.resize((w2, h2), Image.LANCZOS)
        im = big.crop(((w2-W)//2, (h2-H)//2, (w2-W)//2 + W, (h2-H)//2 + H))
    return im

def draw_card(text):
    im = base(); ImageDraw.Draw(im).text((W/2, (BAND_Y0+BAND_Y1)/2), text, font=F_CARD, fill=(235, 235, 235), anchor="mm")
    return im

def draw_intro(text):
    im = base(); d = ImageDraw.Draw(im); cy = (BAND_Y0 + BAND_Y1)//2
    a, m = avatar("R", "xursand", 220); im.paste(a, (W//2 - 110, cy - 220), m)
    t1, t2 = text.split(":")
    d.text((W/2, cy + 60), t1.strip(), font=inter(44, "Medium"), fill=(200, 200, 200), anchor="mm")
    d.text((W/2, cy + 130), t2.strip(), font=mont(80, "Bold"), fill=YEL, anchor="mm")
    return im

def draw_add(a, b):
    im = base(); d = ImageDraw.Draw(im); cy = (BAND_Y0 + BAND_Y1)//2
    for i, w in enumerate((a, b)):
        av, m = avatar(w, None, 76); im.paste(av, (W//2 - 130 + i*184, cy - 110), m)
    d.ellipse((W//2-20, cy-92, W//2+20, cy-52), fill=(60, 190, 90))
    d.text((W//2, cy-72), "+", font=inter(36, "Bold"), fill="white", anchor="mm")
    parts = [(f"{P[a]['name']} – {P[a]['role']} ", (220, 220, 220)), ("qo'shdi: ", (60, 190, 90)), (f"{P[b]['name']} – {P[b]['role']}", (220, 220, 220))]
    x = W/2 - sum(d.textlength(t, font=F_SYS) for t, _ in parts)/2
    for t, c in parts:
        d.text((x, cy + 40), t, font=F_SYS, fill=c, anchor="lm"); x += d.textlength(t, font=F_SYS)
    return im

# ---------- timeline ----------
items = []
def add(im, dur, ev):
    p = f"{FR}/f{len(items):03d}.png"; im.save(p); items.append((p, dur, ev))

intro_wav = os.path.join(EP, "intro.wav")
intro_len = len(sf.read(intro_wav)[0]) / sf.info(intro_wav).samplerate if os.path.exists(intro_wav) else 1.5
add(draw_intro(INTRO), max(2.2, intro_len + 0.3), "intro")
last = None
for sc in SCENES:
    k = sc["type"]
    if k == "msg":
        last = sc; L = sc["lines"]; chars = sum(len(l) for l in L)
        for n in range(1, len(L) + 1):
            dur = max(1.65, 0.9 + chars*0.048) if n == len(L) else 0.62
            add(draw_msg(sc["who"], sc["time"], L, sc.get("mood"), n, sc.get("role")), dur, "ding")
    elif k == "punch":
        for i, (c, z) in enumerate([(1, 1.0), (4, 1.02), (9, 1.04), (17, 1.05)]):
            add(draw_punch(last, c, z), 0.18 if i < 3 else 1.6, "laugh" if i == 0 else None)
    elif k == "card":
        add(draw_card(sc["text"]), 1.4, "whoosh")
    elif k == "add":
        add(draw_add(sc["by"], sc["who"]), 1.3, "join")
t_last = last["time"]
for c in range(6):
    add(draw_typing("R", t_last, "xursand", len(CTA), c % 3), 0.25, "type" if c == 0 else None)
for n in range(1, len(CTA) + 1):
    add(draw_msg("R", t_last, CTA, "xursand", n), 0.7 if n < len(CTA) else 3.0, "ding")

# ---------- audio ----------
SR = 44100; rng = np.random.default_rng(1)
total = sum(i[1] for i in items) + 0.3; N = int(total*SR)
def lp(x, c):
    from scipy.signal import lfilter; return lfilter([c], [1, c-1], x)
def tone(f, dur, r):
    n = int(dur*SR); t = np.arange(n)/SR
    return (np.sin(2*np.pi*f*t) + .3*np.sin(4*np.pi*f*t)) * np.minimum(1, t/.005) * np.exp(-t/r)
def load(p, g):
    if not os.path.exists(p): return np.zeros(1)
    x, _ = sf.read(p); x = x.mean(1) if x.ndim > 1 else x
    return x / (np.max(np.abs(x)) + 1e-9) * g
SFX = {"ding": load(f"{A}/teams.wav", .8), "laugh": load(f"{A}/laugh.wav", .55), "intro": load(intro_wav, .9),
       "join": np.concatenate([tone(784, .12, .08), tone(988, .12, .08), tone(1319, .5, .2)]) * .4}
n = int(.6*SR); SFX["whoosh"] = lp(rng.standard_normal(n)*np.hanning(n), .08) * 1.2
m = int(.012*SR)
SFX["type"] = lp(np.concatenate([np.zeros(int(.09*SR)) if k % 2 else rng.standard_normal(m)*np.exp(-np.arange(m)/SR*400) for k in range(14)]), .5) * .25
mix = np.zeros(N); t = 0.0
for _, dur, ev in items:
    if ev:
        s = SFX[ev]; i = int(t*SR); mix[i:i+len(s)] += s[:N-i]
    t += dur
mix /= np.max(np.abs(mix)) * 1.05
with wave.open(f"{EP}/audio.wav", "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR); f.writeframes((mix*32767).astype(np.int16).tobytes())

# ---------- encode ----------
with open(f"{EP}/list.txt", "w") as f:
    for p, d, _ in items: f.write(f"file '{p}'\nduration {d}\n")
    f.write(f"file '{items[-1][0]}'\n")
tmp = f"{EP}/tmp.mp4"
subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{EP}/list.txt", "-i", f"{EP}/audio.wav",
                "-vf", "fps=30,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
                "-c:a", "aac", "-b:a", "160k", "-af", "loudnorm=I=-16:TP=-1.5", "-shortest", tmp], check=True)
os.replace(tmp, f"{EP}/video.mp4")
shutil.rmtree(FR, ignore_errors=True)
for x in ("list.txt", "audio.wav"): os.remove(f"{EP}/{x}")
print(json.dumps({"video": f"{EP}/video.mp4", "seconds": round(total, 1)}))
