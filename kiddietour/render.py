"""Render the episode frames from build/timeline.json into video chunks.

Usage: python render.py [--fps 30] [--workers 4] [--start S --end E] [--still T out.png]
"""
import argparse, bisect, json, math, os, random, subprocess, sys
from multiprocessing import Pool
import numpy as np
import soundfile as sf
from PIL import Image, ImageDraw, ImageFilter

import art
from script import LETTERS, TITLE, SUBTITLE, CHANNEL

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.environ.get("KT_BUILD", os.path.join(HERE, "build"))
W, H = art.W, art.H

LETTER_POS = (715, 430)
OBJECT_POS = (1205, 430)
WORD_POS = (960, 770)
RIO_X, MIA_X, FLOOR = 255, 1665, 1052
CHAR_H = 640


# ------------------------------------------------------------------ easing
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def ease_out_back(u, s=1.9):
    u = clamp(u) - 1
    return 1 + (s + 1) * u ** 3 + s * u ** 2


def ease_in_out(u):
    u = clamp(u)
    return u * u * (3 - 2 * u)


def paste(canvas, img, cx, cy, scale=1.0, angle=0.0, alpha=1.0, sx=None, sy=None):
    """Composite img centred at (cx, cy) with scale/rotation/opacity."""
    if alpha <= 0.01 or scale <= 0.01:
        return
    sx = scale if sx is None else sx * scale
    sy = scale if sy is None else sy * scale
    if abs(sx - 1) > 0.004 or abs(sy - 1) > 0.004:
        img = img.resize((max(1, int(img.width * sx)), max(1, int(img.height * sy))), Image.BILINEAR)
    if abs(angle) > 0.2:
        img = img.rotate(angle, resample=Image.BICUBIC, expand=True)
    if alpha < 0.99:
        img = img.copy()
        img.putalpha(img.getchannel("A").point(lambda v: int(v * alpha)))
    x, y = int(cx - img.width / 2), int(cy - img.height / 2)
    canvas.alpha_composite(img, (x, y)) if x >= 0 and y >= 0 and x + img.width <= W and y + img.height <= H \
        else safe_composite(canvas, img, x, y)


def safe_composite(canvas, img, x, y):
    l, t = max(0, x), max(0, y)
    r, b = min(W, x + img.width), min(H, y + img.height)
    if r <= l or b <= t:
        return
    canvas.alpha_composite(img.crop((l - x, t - y, r - x, b - y)), (l, t))


# ------------------------------------------------------------------ assets
class Assets:
    def __init__(self):
        self.bg = art.background()
        self.tree = art.alphabet_tree()
        self.clouds = [art.cloud(w) for w in (300, 220, 360, 260)]
        self.balloons = [art.balloon(c) for c in [(255, 70, 90), (60, 150, 255), (255, 200, 30), (160, 90, 240), (70, 200, 100)]]
        self.butterfly = art.svg_img("1f98b", 70)
        self.stars = [art.star_shape(r, c) for r, c in [(10, (255, 240, 120)), (14, (255, 255, 255)), (9, (255, 200, 240))]]
        cols = [(255, 80, 80), (255, 170, 40), (255, 230, 60), (90, 210, 100), (70, 170, 255), (170, 100, 250), (255, 110, 190)]
        self.sparks = [art.star_shape(r, c) for c in cols for r in (12, 18)]
        self.confetti = []
        for c in cols:
            for shape in range(2):
                im = Image.new("RGBA", (24, 24), (0, 0, 0, 0))
                d = ImageDraw.Draw(im)
                (d.ellipse if shape else d.rectangle)((3, 6, 21, 18), fill=c + (255,))
                self.confetti.append(im)
        self.rio = art.character("rio", CHAR_H)
        self.mia = art.character("mia", CHAR_H)
        self.letters = [art.letter_img(L, i) for i, (L, *_r) in enumerate(LETTERS)]
        self.objects = [art.object_img(a, 430 if a[1] not in ("1f690", "1f993", "1f418") else 450) for _, _, a, _, _ in LETTERS]
        self.words = [art.text3d(w, 112, art.PALETTE[i % len(art.PALETTE)], depth=10, outline=9) for i, (_, w, *_r) in enumerate(LETTERS)]
        self.small_letters = [im.resize((im.width // 3, im.height // 3), Image.LANCZOS) for im in self.letters]
        self.blocks = [art.block(L, i) for i, (L, *_r) in enumerate(LETTERS)]
        self.logo_big = art.rainbow_text(CHANNEL, 190, depth=16, outline=12)
        self.logo_small = self.logo_big.resize((self.logo_big.width // 4, self.logo_big.height // 4), Image.LANCZOS)
        self.title = art.text3d(TITLE, 96, art.PALETTE[2], depth=12, outline=10)
        self.subtitle = art.text3d(SUBTITLE, 60, art.PALETTE[7], depth=7, outline=7)
        self.your_turn = art.text3d("Your turn!", 84, art.PALETTE[5], depth=9, outline=8)
        self.bye = art.rainbow_text("Bye-bye!", 170, depth=14, outline=11)
        self.whole = art.text3d("A to Z!", 120, art.PALETTE[0], depth=12, outline=10)
        self.glow = art.glow(260, (255, 255, 230), 210)
        self.glow_small = art.glow(80, (255, 255, 200), 230)
        p = art.rounded_panel(1010, 720, 60, (255, 255, 255, 135), (255, 255, 255, 220), 6)
        self.panel = p.filter(ImageFilter.GaussianBlur(1.5))
        self.subscribe = self._subscribe()
        self.drop = self._drop()
        self.bubble = self._bubble()
        self.sub_cache = {}

    def _subscribe(self):
        im = Image.new("RGBA", (620, 170), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((8, 14, 612, 166), 70, fill=(150, 0, 20))
        d.rounded_rectangle((0, 0, 604, 150), 70, fill=(235, 30, 45), outline=(255, 255, 255), width=8)
        d.text((270, 76), "SUBSCRIBE", font=art.font(78, 700), fill=(255, 255, 255), anchor="mm")
        # bell
        bx, by = 530, 74
        d.pieslice((bx - 34, by - 40, bx + 34, by + 30), 180, 360, fill=(255, 215, 0))
        d.rectangle((bx - 34, by - 6, bx + 34, by + 22), fill=(255, 215, 0))
        d.rounded_rectangle((bx - 42, by + 16, bx + 42, by + 28), 6, fill=(255, 215, 0))
        d.ellipse((bx - 9, by + 26, bx + 9, by + 42), fill=(255, 215, 0))
        return im

    def _drop(self):
        im = Image.new("RGBA", (16, 30), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.polygon([(8, 0), (15, 18), (1, 18)], fill=(90, 170, 255, 230))
        d.ellipse((1, 12, 15, 28), fill=(90, 170, 255, 230))
        return im

    def _bubble(self):
        im = Image.new("RGBA", (130, 130), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse((4, 4, 126, 126), fill=(200, 240, 255, 70), outline=(255, 255, 255, 200), width=5)
        return im

    def subtitle_img(self, who, text):
        key = (who, text)
        if key in self.sub_cache:
            return self.sub_cache[key]
        names = {"rio": ("Rio", (235, 40, 45)), "mia": ("Mia", (150, 60, 220)), "both": ("Rio & Mia", (240, 70, 150))}
        name, col = names[who]
        f = art.font(50, 600)
        fn = art.font(50, 700)
        nw = fn.getlength(name + ": ")
        tw = f.getlength(text)
        w = int(nw + tw + 70)
        im = Image.new("RGBA", (w, 84), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, 83), 40, fill=(30, 20, 60, 175))
        d.text((35, 42), name + ": ", font=fn, fill=col, anchor="lm", stroke_width=3, stroke_fill=(255, 255, 255))
        d.text((35 + nw, 42), text, font=f, fill=(255, 255, 255), anchor="lm")
        self.sub_cache[key] = im
        return im


# ------------------------------------------------------------------ timeline
class Timeline:
    def __init__(self, fps):
        with open(os.path.join(BUILD, "timeline.json")) as f:
            tl = json.load(f)
        self.total = tl["total"]
        self.segs = tl["segments"]
        self.events = tl["events"]
        self.seg_starts = [s["start"] for s in self.segs]
        self.acts = [e for e in self.events if e["type"] == "act"]
        self.says = [e for e in self.events if e["type"] == "say"]
        self.say_starts = [e["t"] for e in self.says]
        self.fps = fps
        # speaking envelopes per frame
        n = int(self.total * fps) + 2
        self.env = {}
        for sp in ("rio", "mia"):
            a, sr = sf.read(os.path.join(BUILD, f"stem_{sp}.wav"), dtype="float32")
            hop = sr / fps
            e = np.zeros(n)
            for i in range(n):
                seg = a[int(i * hop): int((i + 1) * hop)]
                e[i] = np.sqrt(np.mean(seg ** 2)) if len(seg) else 0
            e = np.clip(e / 0.1, 0, 1)
            sm = np.zeros_like(e)
            for i in range(1, n):  # attack/release smoothing
                k = 0.6 if e[i] > sm[i - 1] else 0.25
                sm[i] = sm[i - 1] + (e[i] - sm[i - 1]) * k
            self.env[sp] = sm

    def seg_at(self, t):
        i = max(0, bisect.bisect_right(self.seg_starts, t) - 1)
        return i, self.segs[i]

    def seg_acts(self, si):
        return [e for e in self.acts if e["seg"] == si]

    def seg_says(self, si):
        return [e for e in self.says if e["seg"] == si]

    def act_times(self, name):
        return [e["t"] for e in self.acts if e["name"] == name]

    def current_say(self, t):
        i = bisect.bisect_right(self.say_starts, t) - 1
        if i < 0:
            return None
        e = self.says[i]
        nxt = self.says[i + 1]["t"] if i + 1 < len(self.says) else 1e9
        if t <= min(e["t"] + e["dur"] + 0.6, nxt):
            return e
        return None


# ------------------------------------------------------------------ particles
def burst(canvas, A, t, t0, cx, cy, n=18, seed=0, speed=520, life=1.3, spread=2 * math.pi, up=0.0):
    u = t - t0
    if u < 0 or u > life:
        return
    rnd = random.Random(seed)
    for i in range(n):
        ang = rnd.uniform(0, spread) - spread / 2 - math.pi / 2 if spread < 6 else rnd.uniform(0, 2 * math.pi)
        v = rnd.uniform(0.4, 1.0) * speed
        x = cx + math.cos(ang) * v * u
        y = cy + math.sin(ang) * v * u + 420 * u * u - up * u
        img = A.sparks[rnd.randrange(len(A.sparks))]
        a = clamp(1 - (u / life) ** 2)
        paste(canvas, img, x, y, scale=0.7 + 0.6 * math.sin(clamp(u / life) * math.pi), alpha=a, angle=u * 200 * (1 if i % 2 else -1))


def confetti(canvas, A, t, t0, dur, n=60, seed=3):
    u = t - t0
    if u < 0 or u > dur + 4:
        return
    rnd = random.Random(seed)
    for i in range(n):
        delay = rnd.uniform(0, dur)
        uu = u - delay
        if uu < 0 or uu > 4:
            continue
        x = rnd.uniform(40, W - 40) + 40 * math.sin(uu * 3 + i)
        y = -30 + uu * rnd.uniform(260, 380)
        img = A.confetti[i % len(A.confetti)]
        paste(canvas, img, x, y, sx=abs(math.cos(uu * 5 + i)) * 0.9 + 0.1, sy=1.0, angle=(uu * 180 + i * 40) % 360)


# ------------------------------------------------------------------ ambient
def ambient(canvas, A, t):
    for i, c in enumerate(A.clouds):
        speed = 12 + i * 5
        x = ((i * 560 + t * speed) % (W + 500)) - 400
        canvas.alpha_composite(c, (int(x), [40, 150, 70, 190][i]))
    for i in range(10):
        a = 0.5 + 0.5 * math.sin(t * 2.2 + i * 1.7)
        x = (i * 211 + 90) % 1800 + 60
        y = (i * 97) % 260 + 30
        paste(canvas, A.stars[i % 3], x, y, scale=0.6 + 0.5 * a, alpha=0.35 + 0.6 * a, angle=t * 30 + i * 20)
    for i, b in enumerate(A.balloons):
        period = 22 + i * 3
        u = ((t + i * 5.3) % period) / period
        x = [520, 1380, 650, 1250, 960][i] + 40 * math.sin(t * 0.8 + i)
        y = H + 120 - u * (H + 400)
        paste(canvas, b, x, y, angle=4 * math.sin(t * 1.3 + i))
    for i in range(3):
        x = 960 + 760 * math.sin(t * 0.13 + i * 2.1)
        y = 520 + 260 * math.sin(t * 0.21 + i * 1.3) + 25 * math.sin(t * 3 + i)
        flap = 0.25 + 0.75 * abs(math.sin(t * 9 + i))
        paste(canvas, A.butterfly, x, y, sx=flap, sy=1.0, angle=10 * math.sin(t * 2 + i))


# ------------------------------------------------------------------ characters
def draw_char(canvas, A, TL, name, t, fi, seg, si, intro_enter):
    img = A.rio if name == "rio" else A.mia
    home = RIO_X if name == "rio" else MIA_X
    ph = 0 if name == "rio" else 1.9
    if seg["kind"] == "title":
        return
    x = home
    if intro_enter is not None:
        u = clamp((t - intro_enter) / 1.5)
        if u <= 0:
            return
        off = -560 if name == "rio" else 560
        x = home + off * (1 - ease_in_out(u))
        hop = abs(math.sin(u * math.pi * 3)) * 60 * (1 - u)
    else:
        hop = 0
    env = TL.env[name][min(fi, len(TL.env[name]) - 1)]
    dy = -7 * math.sin(t * 2 * math.pi * 0.7 + ph) - hop - 16 * env
    ang = 1.6 * math.sin(t * 2 * math.pi * 0.45 + ph) + 2.5 * env * math.sin(t * 13 + ph)
    sx, sy = 1 - 0.012 * env, 1 + 0.025 * env
    for tj in TL.act_times("jump"):
        u = (t - tj) / 0.7
        if 0 <= u <= 1:
            dy -= 95 * math.sin(u * math.pi)
            if u > 0.85:
                sy *= 0.96; sx *= 1.03
    if seg["kind"] == "ending":
        beat = t * 2 * math.pi * 1.1
        ang += 8 * math.sin(beat + ph)
        dy -= 28 * abs(math.sin(beat + ph))
    for tw in TL.act_times("wave"):
        u = t - tw
        if 0 <= u <= 4:
            ang += 7 * math.sin(u * 9) * (1 - u / 4)
    # rotate around feet: compute centre after rotation
    w = int(img.width * sx); h = int(img.height * sy)
    im = img.resize((w, h), Image.BILINEAR) if (abs(sx - 1) > 0.003 or abs(sy - 1) > 0.003) else img
    th = math.radians(ang)
    im2 = im.rotate(ang, resample=Image.BICUBIC, expand=True) if abs(ang) > 0.15 else im
    fx, fy = x, FLOOR + dy
    cx = fx - (h / 2) * math.sin(th)
    cy = fy - (h / 2) * math.cos(th)
    # floor shadow
    sh_w = int(260 * (1 - min(0.5, -dy / 300)))
    shadow = Image.new("RGBA", (sh_w, 40), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse((0, 0, sh_w - 1, 39), fill=(40, 70, 30, 80))
    paste(canvas, shadow, x, FLOOR - 8)
    safe_composite(canvas, im2, int(cx - im2.width / 2), int(cy - im2.height / 2))


# ------------------------------------------------------------------ segments
def first(acts, name):
    for e in acts:
        if e["name"] == name:
            return e["t"]
    return None


def letter_segment(canvas, A, TL, t, si, seg):
    i = seg["data"]["i"]
    acts = TL.seg_acts(si)
    says = TL.seg_says(si)
    t_letter = first(acts, "letter_in")
    t_obj = first(acts, "object_in")
    t_turn = first(acts, "your_turn")
    t_praise = first(acts, "praise")
    t_jump = first(acts, "jump")
    end = seg["end"]
    exit_u = clamp((t - (end - 0.4)) / 0.4)
    out_s = 1 - ease_in_out(exit_u)
    # panel fades in at segment start
    pa = clamp((t - seg["start"]) / 0.4) * out_s
    canvas.alpha_composite(A.panel if pa > 0.99 else _fade(A.panel, pa), (455, 85)) if pa > 0.01 else None
    # letter
    if t >= t_letter:
        u = t - t_letter
        s = ease_out_back(u / 0.6)
        pulse = 0
        for e in [says[j] for j in (0, 3) if j < len(says)]:
            if e["t"] <= t <= e["t"] + e["dur"]:
                pulse = 0.07 * abs(math.sin((t - e["t"]) * 6))
        ang = 3 * math.sin(u * 2.1)
        dy = 10 * math.sin(u * 2.4)
        paste(canvas, A.glow, LETTER_POS[0], LETTER_POS[1], scale=0.85 * s * out_s, alpha=0.7)
        paste(canvas, A.letters[i], LETTER_POS[0], LETTER_POS[1] + dy, scale=s * (1 + pulse + 0.015 * math.sin(u * 3)) * out_s, angle=ang)
    if t_letter <= t < t_letter + 1.4:
        burst(canvas, A, t, t_letter + 0.1, LETTER_POS[0], LETTER_POS[1], n=16, seed=i * 7)
    # object
    if t >= t_obj:
        u = t - t_obj
        s = ease_out_back(u / 0.55) * out_s
        draw_object(canvas, A, i, u, s)
        if u < 1.4:
            burst(canvas, A, t, t_obj + 0.05, OBJECT_POS[0], OBJECT_POS[1], n=14, seed=i * 13 + 1)
    # word label appears when Mia says it
    t_word = says[1]["t"] if len(says) > 1 else t_obj
    if t >= t_word:
        u = t - t_word
        s = ease_out_back(u / 0.5) * out_s
        pulse = 0
        if t_turn and t_turn <= t <= (t_praise or end):
            pulse = 0.06 * (0.5 + 0.5 * math.sin((t - t_turn) * 7))
        paste(canvas, A.words[i], WORD_POS[0], WORD_POS[1], scale=s * (1 + pulse))
    # your turn bubble + countdown dots
    if t_turn and t_turn <= t < (t_praise or end):
        u = t - t_turn
        s = ease_out_back(u / 0.45)
        paste(canvas, A.your_turn, 960, 135, scale=s * (1 + 0.04 * math.sin(u * 6)))
        turn_say = says[4] if len(says) > 4 else None
        if turn_say:
            wait_start = turn_say["t"] + turn_say["dur"]
            if t >= wait_start:
                k = (t - wait_start) / max(0.1, (t_praise or end) - wait_start)
                for j in range(3):
                    on = k > j / 3
                    col = (255, 120, 180, 255) if on else (255, 255, 255, 170)
                    dot = Image.new("RGBA", (40, 40), (0, 0, 0, 0))
                    ImageDraw.Draw(dot).ellipse((2, 2, 38, 38), fill=col, outline=(120, 60, 160, 255), width=4)
                    paste(canvas, dot, 910 + j * 50, 860, scale=1.25 if on else 1.0)
    if t_praise:
        burst(canvas, A, t, t_praise, 960, 450, n=34, seed=i * 31 + 5, speed=760, life=1.5)
    if t_jump:
        burst(canvas, A, t, t_jump + 0.2, 960, 300, n=10, seed=i * 3 + 2, speed=400)
    # magical whoosh trail at the start of each letter
    u = t - seg["start"]
    if 0 <= u < 0.9:
        for k in range(14):
            v = u - k * 0.03
            if v < 0:
                continue
            x = 300 + v / 0.9 * 1400
            y = 500 - 260 * math.sin(v / 0.9 * math.pi)
            paste(canvas, A.sparks[(k + i) % len(A.sparks)], x, y, scale=1.2 - k * 0.06, alpha=clamp(1 - k / 14))


def _fade(img, a):
    im = img.copy()
    im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    return im


def draw_object(canvas, A, i, u, s):
    anim = LETTERS[i][3]
    x, y = OBJECT_POS
    ang, dy, dx, sx, sy = 0.0, 0.0, 0.0, 1.0, 1.0
    if anim == "bounce":
        ph = (u * 1.6) % 1
        dy = -150 * math.sin(ph * math.pi)
        if ph < 0.08 or ph > 0.92:
            sx, sy = 1.08, 0.9
        ang = u * 120
    elif anim == "wiggle":
        ang = 6 * math.sin(u * 2 * math.pi * 1.2); dy = 6 * math.sin(u * 5)
    elif anim == "float":
        dy = 14 * math.sin(u * 2 * math.pi * 0.55); ang = 2 * math.sin(u * 2)
    elif anim == "shine":
        dy = 10 * math.sin(u * 3); sx = sy = 1 + 0.03 * math.sin(u * 4)
        for k in range(4):
            a = u * 1.2 + k * math.pi / 2
            paste(canvas, A.stars[1], x + 230 * math.cos(a), y + 200 * math.sin(a), scale=0.9 + 0.4 * math.sin(u * 5 + k),
                  alpha=0.9 * s, angle=u * 90)
    elif anim == "swim":
        paste(canvas, A.glow, x, y, scale=0.9 * s, alpha=0.5)
        dx = 45 * math.sin(u * 2 * math.pi * 0.35); ang = 6 * math.sin(u * 2 * math.pi * 0.7); dy = 10 * math.sin(u * 3)
        for k in range(6):
            v = (u * 0.5 + k / 6) % 1
            paste(canvas, A.bubble, x - 170 + k * 60 + 15 * math.sin(u * 3 + k), y + 230 - v * 470, scale=(0.25 + 0.15 * (k % 3)) * s, alpha=1 - v)
    elif anim == "fly":
        dx = 35 * math.sin(u * 1.7); dy = 30 * math.sin(u * 2.3) - 20; ang = 10 * math.sin(u * 2)
    elif anim == "swing":
        ang = 14 * math.sin(u * 2 * math.pi * 0.7); dy = -4 * abs(math.sin(u * 2 * math.pi * 0.7))
    elif anim == "waddle":
        ang = 9 * math.sin(u * 2 * math.pi * 1.4); dx = 25 * math.sin(u * 2 * math.pi * 0.35)
        rnd = random.Random(4)
        for k in range(22):
            fx = rnd.uniform(-250, 250); sp = rnd.uniform(60, 120)
            fy = ((u * sp + rnd.uniform(0, 500)) % 500) - 250
            dot = A.bubble
            paste(canvas, dot, x + fx + 10 * math.sin(u + k), y + fy, scale=0.12, alpha=0.9 * s)
    elif anim == "hop":
        ph = (u * 1.4) % 1
        dy = -110 * math.sin(ph * math.pi); dx = 20 * math.sin(u * 1.2)
        if ph < 0.07 or ph > 0.93:
            sx, sy = 1.06, 0.93
    elif anim == "spin":
        paste(canvas, A.glow, x, y, scale=1.0 * s * (1 + 0.06 * math.sin(u * 4)), alpha=0.9)
        ang = 8 * math.sin(u * 1.5); sx = sy = 1 + 0.04 * math.sin(u * 4)
    elif anim == "rain":
        dy = 8 * math.sin(u * 3)
        rnd = random.Random(9)
        for k in range(26):
            fx = rnd.uniform(-260, 260); sp = rnd.uniform(420, 620); off = rnd.uniform(0, 600)
            fy = ((u * sp + off) % 600) - 330
            paste(canvas, A.drop, x + fx, y + fy, alpha=0.85 * s)
    elif anim == "drive":
        dx = 40 * math.sin(u * 1.1); dy = -3 * abs(math.sin(u * 18)); ang = 1.5 * math.sin(u * 18)
        for k in range(3):
            line = Image.new("RGBA", (90, 8), (255, 255, 255, 200))
            paste(canvas, line, x + dx + 250 + 25 * math.sin(u * 8 + k), y - 60 + k * 50, alpha=0.7 * s)
    elif anim == "yoyo":
        ph = 0.5 - 0.5 * math.cos(u * 2 * math.pi * 0.7)
        dy = -150 + 220 * ph; ang = u * 360
        d = ImageDraw.Draw(canvas)
        if s > 0.5:
            d.line((x, 120, x, y + dy), fill=(120, 80, 160), width=5)
    paste(canvas, A.objects[i], x + dx, y + dy, scale=s, angle=ang, sx=sx, sy=sy)


def title_segment(canvas, A, TL, t, si, seg):
    u = t - seg["start"]
    end_u = clamp((t - (seg["end"] - 0.5)) / 0.5)
    k = 1 - ease_in_out(end_u)
    paste(canvas, A.glow, 960, 420, scale=2.0 * k, alpha=0.8)
    paste(canvas, A.logo_big, 960, 300 + 12 * math.sin(u * 2.5), scale=ease_out_back(u / 0.8) * k)
    paste(canvas, A.title, 960, 560, scale=ease_out_back((u - 0.6) / 0.6) * k)
    paste(canvas, A.subtitle, 960, 690, scale=ease_out_back((u - 1.1) / 0.6) * k)
    burst(canvas, A, t, seg["start"] + 0.3, 960, 300, n=30, seed=1, speed=800, life=1.6)
    burst(canvas, A, t, seg["start"] + 1.4, 960, 600, n=24, seed=2, speed=700, life=1.6)


def tree_layer(canvas, A, t, alpha=1.0, y=230):
    paste(canvas, A.tree, 960, y + A.tree.height / 2 + 4 * math.sin(t * 1.3), alpha=alpha, angle=0.8 * math.sin(t * 0.9))


def review_segment(canvas, A, TL, t, si, seg):
    acts = TL.seg_acts(si)
    t_in = first(acts, "blocks_in")
    hl, hl_t = None, 0
    for e in acts:
        if e["name"].startswith("hl:") and e["t"] <= t:
            hl, hl_t = e["name"][3:], e["t"]
    cols = 9
    for i, (L, *_r) in enumerate(LETTERS):
        row, col = divmod(i, cols)
        n_in_row = cols if row < 2 else 26 - 2 * cols
        x = 960 + (col - (n_in_row - 1) / 2) * 112
        y = 200 + row * 132
        s = ease_out_back((t - t_in - i * 0.05) / 0.45)
        lift, sc = 0, 1.0
        on = hl in (L,) or (hl == "ABC" and L in "ABC")
        if on:
            uu = t - hl_t
            sc = 1 + 0.32 * ease_out_back(uu / 0.25)
            lift = -18
            paste(canvas, A.glow_small, x, y + lift, scale=1.1, alpha=0.95)
        elif hl == "all":
            sc = 1 + 0.15 * max(0, math.sin((t - hl_t) * 6 - i * 0.35))
        paste(canvas, A.blocks[i], x, y + lift + 4 * math.sin(t * 2 + i), scale=s * sc)
    # big letter of the one currently highlighted
    if hl and len(hl) == 1:
        idx = ord(hl) - 65
        uu = t - hl_t
        paste(canvas, A.letters[idx], 960, 770, scale=0.58 * ease_out_back(uu / 0.3))
    elif hl == "ABC":
        for j in range(3):
            paste(canvas, A.letters[j], 760 + j * 200, 770, scale=0.45 * ease_out_back((t - hl_t - j * 0.5) / 0.3))
    elif hl == "all":
        paste(canvas, A.whole, 960, 760, scale=ease_out_back((t - hl_t) / 0.5) * (1 + 0.04 * math.sin(t * 6)))
    t_f = first(acts, "fanfare")
    if t_f:
        confetti(canvas, A, t, t_f, 2.5, n=80, seed=7)


def ending_segment(canvas, A, TL, t, si, seg):
    acts = TL.seg_acts(si)
    tree_layer(canvas, A, t)
    confetti(canvas, A, t, seg["start"], seg["end"] - seg["start"], n=110, seed=11)
    t_sub = first(acts, "subscribe")
    t_wave = first(acts, "wave")
    if t_sub and t >= t_sub and (t_wave is None or t < t_wave + 0.3):
        u = t - t_sub
        k = 1 - clamp((t - t_wave) / 0.3) if t_wave and t > t_wave else 1
        click = 0.92 if 1.2 < u < 1.35 else 1.0
        paste(canvas, A.subscribe, 960, 560, scale=ease_out_back(u / 0.5) * click * (1 + 0.03 * math.sin(u * 5)) * k)
        if 1.25 < u < 2.6:
            burst(canvas, A, t, t_sub + 1.25, 960, 560, n=20, seed=21, speed=600)
    if t_wave and t >= t_wave:
        u = t - t_wave
        paste(canvas, A.bye, 960, 330 + 15 * math.sin(u * 4), scale=ease_out_back(u / 0.6), angle=4 * math.sin(u * 3))


# ------------------------------------------------------------------ frame
def render_frame(A, TL, fi):
    t = fi / TL.fps
    si, seg = TL.seg_at(t)
    canvas = A.bg.copy()
    ambient(canvas, A, t)
    kind = seg["kind"]
    intro_enter = None
    if kind == "intro":
        intro_enter = first(TL.seg_acts(si), "enter")
        tree_layer(canvas, A, t)
    elif kind == "title":
        title_segment(canvas, A, TL, t, si, seg)
    elif kind == "letter":
        letter_segment(canvas, A, TL, t, si, seg)
    elif kind == "review":
        review_segment(canvas, A, TL, t, si, seg)
    elif kind == "ending":
        ending_segment(canvas, A, TL, t, si, seg)
    for name in ("rio", "mia"):
        draw_char(canvas, A, TL, name, t, fi, seg, si, intro_enter)
    if kind != "title":
        paste(canvas, A.logo_small, 1800, 52, scale=0.75, alpha=0.9)
    # subtitles
    e = TL.current_say(t)
    if e:
        im = A.subtitle_img(e["who"], e["text"])
        a = clamp((t - e["t"]) / 0.15)
        paste(canvas, im, 960, 1010, alpha=a)
    # fade from/to black
    fade = min(clamp(t / 0.6), clamp((TL.total - t) / 1.0))
    if fade < 1:
        canvas = Image.blend(Image.new("RGBA", (W, H), (0, 0, 0, 255)), canvas, fade)
    return canvas.convert("RGB")


_A = _TL = None


def _init(fps):
    global _A, _TL
    _A, _TL = Assets(), Timeline(fps)


def render_chunk(args):
    k, f0, f1, fps, out = args
    _init(fps) if _A is None else None
    cmd = ["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(fps),
           "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-threads", "1", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for fi in range(f0, f1):
        p.stdin.write(render_frame(_A, _TL, fi).tobytes())
        if (fi - f0) % 300 == 0:
            print(f"chunk {k}: {fi - f0}/{f1 - f0}", flush=True)
    p.stdin.close()
    p.wait()
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--workers", type=int, default=os.cpu_count())
    ap.add_argument("--start", type=float, default=0)
    ap.add_argument("--end", type=float, default=None)
    ap.add_argument("--still", nargs=2, metavar=("T", "OUT"))
    a = ap.parse_args()
    if a.still:
        _init(a.fps)
        render_frame(_A, _TL, int(float(a.still[0]) * a.fps)).save(a.still[1], quality=88)
        return
    with open(os.path.join(BUILD, "timeline.json")) as f:
        total = json.load(f)["total"]
    end = a.end or total
    f0, f1 = int(a.start * a.fps), int(end * a.fps)
    n = max(1, a.workers * 3)
    edges = np.linspace(f0, f1, n + 1).astype(int)
    os.makedirs(os.path.join(BUILD, "chunks"), exist_ok=True)
    jobs = [(k, edges[k], edges[k + 1], a.fps, os.path.join(BUILD, "chunks", f"c{k:03d}.mp4")) for k in range(n)]
    with Pool(a.workers) as pool:
        outs = pool.map(render_chunk, jobs, chunksize=1)
    with open(os.path.join(BUILD, "chunks", "list.txt"), "w") as f:
        for o in outs:
            f.write(f"file '{os.path.abspath(o)}'\n")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i",
                    os.path.join(BUILD, "chunks", "list.txt"), "-c", "copy", os.path.join(BUILD, "video_only.mp4")], check=True)
    print("video done")


if __name__ == "__main__":
    main()
