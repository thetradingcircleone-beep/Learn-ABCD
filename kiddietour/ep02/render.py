"""KiddieTour Ep.2 frame renderer: backgrounds, character animation, camera,
motion graphics, transitions, then parallel encode + mux with audio/subtitles."""
import json, math, os, sys, subprocess, pickle
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import props
from clay import Canvas, trim

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.join(HERE, 'build')
W, H = 1920, 1080
FONT = os.path.join(HERE, 'assets', 'Fredoka.ttf')
RAINBOW = ['#ff4f5e', '#ff9f1c', '#ffd21f', '#3ccf4e', '#2f9bff', '#9b5de5']
CCOL = {'red': '#e8232c', 'blue': '#1f78e6', 'yellow': '#ffc400', 'green': '#2fb336'}
CSTROKE = {'red': '#7a0d12', 'blue': '#0b3a7a', 'yellow': '#a85a00', 'green': '#145c17'}
ORDER = ['gigi', 'rio', 'mia', 'leo', 'elly']
HEIGHT = {'elly': 330, 'leo': 300, 'rio': 470, 'mia': 470, 'gigi': 520}
F_CENTER = {'gigi': (300, 955), 'rio': (620, 955), 'elly': (960, 1005), 'mia': (1300, 955), 'leo': (1620, 962)}
F_RIGHT = {'gigi': (860, 955), 'rio': (1090, 955), 'elly': (1345, 1005), 'mia': (1575, 955), 'leo': (1795, 962)}
F_GAME = {'gigi': (190, 1075), 'rio': (480, 1075), 'elly': (960, 1078), 'mia': (1440, 1075), 'leo': (1740, 1078)}
BPM = 116


def hexc(c):
    c = c.lstrip('#'); return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def smooth(x):
    x = clamp(x); return x * x * (3 - 2 * x)


def out_back(x, s=1.9):
    x = clamp(x) - 1; return 1 + (s + 1) * x ** 3 + s * x ** 2


def elastic(x):
    x = clamp(x)
    if x in (0, 1):
        return x
    return 2 ** (-10 * x) * math.sin((x * 10 - 0.75) * 2 * math.pi / 3) + 1


def font(size):
    f = ImageFont.truetype(FONT, size)
    try:
        f.set_variation_by_name('Bold')
    except Exception:
        pass
    return f


# ---------------------------------------------------------------- text sprites
_TCACHE = {}


def text_img(text, size, fill, stroke='#ffffff', sw=None, shadow=True):
    key = (text, size, fill, stroke, sw, shadow)
    if key in _TCACHE:
        return _TCACHE[key]
    f = font(size); sw = int(size * 0.09) if sw is None else sw
    bb = f.getbbox(text, stroke_width=sw)
    w, h = bb[2] - bb[0] + 24, bb[3] - bb[1] + 30
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    ox, oy = 12 - bb[0], 10 - bb[1]
    if shadow:
        sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((ox + 4, oy + 9), text, font=f, fill=(40, 20, 60, 110), stroke_width=sw, stroke_fill=(40, 20, 60, 110))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(4))); d = ImageDraw.Draw(im)
    d.text((ox, oy), text, font=f, fill=fill, stroke_width=sw, stroke_fill=stroke)
    # glossy top highlight
    hl = Image.new('L', (w, h), 0)
    ImageDraw.Draw(hl).text((ox, oy), text, font=f, fill=255)
    grad = Image.linear_gradient('L').resize((w, h)).point(lambda v: max(0, 90 - v))
    from PIL import ImageChops
    hl = ImageChops.multiply(hl, grad)
    white = Image.new('RGBA', (w, h), (255, 255, 255, 0)); white.putalpha(hl)
    im = Image.alpha_composite(im, white)
    _TCACHE[key] = im
    return im


def pill(text, size, bg, fg='#ffffff'):
    key = ('pill', text, size, bg, fg)
    if key in _TCACHE:
        return _TCACHE[key]
    f = font(size); bb = f.getbbox(text)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    pw, ph = tw + size * 1.2, th + size * 0.75
    im = Image.new('RGBA', (int(pw) + 16, int(ph) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((8, 12, pw + 8, ph + 12), radius=ph / 2, fill=(0, 0, 0, 60))
    d.rounded_rectangle((8, 6, pw + 8, ph + 6), radius=ph / 2, fill=bg, outline='#ffffff', width=max(3, size // 9))
    d.text((8 + pw / 2 - tw / 2 - bb[0], 6 + ph / 2 - th / 2 - bb[1]), text, font=f, fill=fg)
    _TCACHE[key] = im
    return im


def paste_c(frame, im, cx, cy, scale=1.0, rot=0.0, alpha=1.0):
    """Paste RGBA image centred at (cx, cy) with scale/rotation/opacity."""
    if scale <= 0.01 or alpha <= 0.01:
        return
    if abs(scale - 1) > 1e-3:
        im = im.resize((max(1, int(im.width * scale)), max(1, int(im.height * scale))), Image.BILINEAR)
    if abs(rot) > 0.2:
        im = im.rotate(rot, resample=Image.BICUBIC, expand=True)
    if alpha < 0.999:
        a = im.getchannel('A').point(lambda v: int(v * alpha)); im = im.copy(); im.putalpha(a)
    frame.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)


def word_letters(frame, word, size, fill, stroke, cx, cy, t, stagger=0.07, dur=0.6, wobble=True, palette=None, scale=1.0):
    f = font(size)
    adv = [f.getlength(ch) for ch in word]; total = sum(adv) * scale
    x = cx - total / 2
    for i, ch in enumerate(word):
        if ch == ' ':
            x += adv[i] * scale; continue
        col = palette[i % len(palette)] if palette else fill
        img = text_img(ch, size, col, stroke)
        p = (t - i * stagger) / dur
        if p <= 0:
            x += adv[i] * scale; continue
        s = elastic(p) * scale
        dy = -(1 - smooth(p)) * 160
        wob = math.sin(t * 4 + i * 0.9) * 10 if wobble and p > 1 else 0
        rot = math.sin(t * 3 + i) * 4 if wobble and p > 1 else 0
        paste_c(frame, img, x + adv[i] * scale / 2, cy + dy + wob, s, rot)
        x += adv[i] * scale


# ---------------------------------------------------------------- backgrounds
def vgrad(stops, w=W, h=H):
    ys = np.linspace(0, 1, h)
    cols = np.zeros((h, 3), np.float32)
    pos = [p for p, _ in stops]; rgb = [hexc(c) for _, c in stops]
    for k in range(3):
        cols[:, k] = np.interp(ys, pos, [c[k] for c in rgb])
    return Image.fromarray(np.repeat(cols[:, None, :], w, axis=1).astype(np.uint8), 'RGB')


def hills(c, y, color, n, seed, rmin=420, rmax=700, wrap=False):
    rng = np.random.default_rng(seed)
    for i in range(n):
        x = (i + rng.uniform(-0.3, 0.3)) * W / (n - 1 if n > 1 else 1)
        rx = rng.uniform(rmin, rmax); ry = rx * rng.uniform(0.35, 0.5)
        for off in ((-W, 0, W) if wrap else (0,)):
            c.ellipse(x + off, y + ry * 0.55, rx, ry, color, gloss=0.08)


def scatter(c, spr, n, y0, y1, seed, hmin, hmax, wrap=False):
    rng = np.random.default_rng(seed); items = []
    for _ in range(n):
        items.append((rng.uniform(0, W), rng.uniform(y0, y1), rng.uniform(hmin, hmax), rng.integers(0, len(spr))))
    items.sort(key=lambda a: a[1])
    return items


def stamp(img, spr, x, ybottom, h, wrap=False):
    s = h / spr.height; im = spr.resize((max(1, int(spr.width * s)), max(1, int(h))), Image.LANCZOS)
    for off in ((-W, 0, W) if wrap else (0,)):
        img.alpha_composite(im, (int(x + off - im.width / 2), int(ybottom - im.height)))


def build_backgrounds(S):
    B = {}
    # -- intro: magical pastel garden
    back = vgrad([(0, '#ff9ad5'), (0.35, '#c7a8ff'), (0.7, '#a6e6ff'), (1, '#e6fbff')])
    c = Canvas(W, H)
    hills(c, 640, '#8fdc7a', 5, 1); hills(c, 760, '#6cc65c', 6, 2, 380, 560)
    c.ellipse(960, 1150, 1300, 300, '#f6d9a6', gloss=0.05)  # path / clearing
    front = c.image()
    for (x, y, h, k) in scatter(None, S['flowers_mix'], 26, 700, 860, 3, 60, 120):
        stamp(front, S['flowers_mix'][k], x, y, h)
    B['intro'] = (back, front)
    # -- meadow (tileable for the run)
    back = vgrad([(0, '#59bdfc'), (0.6, '#bfeaff'), (1, '#e8fbff')])
    c = Canvas(W, H)
    hills(c, 650, '#8fdc7a', 5, 4, wrap=True); hills(c, 770, '#62c255', 6, 5, 380, 560, wrap=True)
    c.ellipse(W / 2, 1180, 1500, 320, '#58b84c', gloss=0.03)
    c.ellipse(W / 2 - W, 1180, 1500, 320, '#58b84c', gloss=0.03); c.ellipse(W / 2 + W, 1180, 1500, 320, '#58b84c', gloss=0.03)
    front = c.image()
    for (x, y, h, k) in scatter(None, S['flowers_mix'], 22, 720, 880, 6, 60, 110):
        stamp(front, S['flowers_mix'][k], x, y, h, wrap=True)
    B['meadow'] = (back, front)
    # -- red garden
    back = vgrad([(0, '#ff8fa8'), (0.55, '#ffd0d8'), (1, '#fff0f2')])
    c = Canvas(W, H)
    hills(c, 660, '#9fe07f', 5, 7); hills(c, 780, '#79cc63', 6, 8, 380, 560)
    front = c.image()
    for (x, y, h, k) in scatter(None, [S['flower_red']], 18, 690, 840, 9, 70, 130):
        stamp(front, S['flower_red'], x, y, h)
    B['red'] = (back, front)
    # -- ocean
    back = vgrad([(0, '#3aa8ff'), (0.38, '#bfe8ff'), (0.39, '#2f8fe8'), (0.62, '#1f6fd0'), (0.7, '#41b5f0'), (1, '#41b5f0')])
    c = Canvas(W, H)
    c.ellipse(W / 2, 1320, 1700, 600, '#ffe2a8', gloss=0.05)
    front = c.image()
    B['ocean'] = (back, front)
    # -- yellow garden
    back = vgrad([(0, '#ffcf3f'), (0.5, '#fff0a8'), (1, '#fffbe0')])
    c = Canvas(W, H)
    hills(c, 680, '#c9e86a', 5, 10); hills(c, 790, '#a9d84f', 6, 11, 380, 560)
    front = c.image()
    for (x, y, h, k) in scatter(None, [S['sunflower']], 16, 700, 830, 12, 140, 230):
        stamp(front, S['sunflower'], x, y, h)
    B['yellow'] = (back, front)
    # -- forest
    back = vgrad([(0, '#7fd6ff'), (0.5, '#c9f2d0'), (1, '#e9ffe9')])
    bk = back.convert('RGBA')
    rng = np.random.default_rng(13)
    for i in range(9):
        stamp(bk, S['trees'][i % 3], i * 240 + rng.uniform(-40, 40), 800, rng.uniform(520, 660))
    back = bk.convert('RGB')
    c = Canvas(W, H)
    c.ellipse(W / 2, 1250, 1700, 480, '#5cc24a', gloss=0.04)
    front = c.image()
    rng = np.random.default_rng(14)
    grass = grass_tuft()
    for _ in range(40):
        stamp(front, grass, rng.uniform(0, W), rng.uniform(820, 1080), rng.uniform(40, 80))
    B['forest'] = (back, front)
    # -- quiz stage
    back = vgrad([(0, '#7b5cff'), (0.6, '#c49bff'), (1, '#ffd1f0')])
    c = Canvas(W, H)
    c.ellipse(W / 2, 1240, 1500, 330, '#ff9bd2', gloss=0.2)
    front = c.image()
    B['quiz'] = (back, front)
    # -- rhyme stage
    back = vgrad([(0, '#2b2a8a'), (0.55, '#7d5cff'), (1, '#ff9bd2')])
    c = Canvas(W, H)
    c.ellipse(W / 2, 1230, 1400, 300, '#ffb86b', gloss=0.25)
    front = c.image()
    B['stage'] = (back, front)
    # -- finale
    back = vgrad([(0, '#5ec2ff'), (0.6, '#ffd6f0'), (1, '#fff3c4')])
    c = Canvas(W, H)
    hills(c, 680, '#8fdc7a', 5, 15); hills(c, 790, '#62c255', 6, 16, 380, 560)
    front = c.image()
    for (x, y, h, k) in scatter(None, S['flowers_mix'], 26, 720, 860, 17, 60, 120):
        stamp(front, S['flowers_mix'][k], x, y, h)
    B['finale'] = (back, front)
    return B


def grass_tuft():
    c = Canvas(200, 160)
    for k, (dx, h, col) in enumerate([(-40, 110, '#3fae3a'), (-15, 150, '#4cc14a'), (10, 125, '#36a033'), (35, 100, '#56c246'), (55, 70, '#3fae3a')]):
        c.tube([(100 + dx, 158), (100 + dx * 1.3, 158 - h * 0.6), (100 + dx * 1.7, 158 - h)], [9, 6, 2], col, gloss=0.2)
    return trim(c.image())


def rainbow_img(R=760, band=46):
    w, h = 2 * R + 40, R + 40
    ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = w / 2, h - 10
    d = np.sqrt((xs - cx) ** 2 + (ys - cy) ** 2)
    ang = np.arctan2(-(ys - cy), xs - cx)  # pi at left, 0 at right
    rgb = np.zeros((h, w, 3), np.float32); a = np.zeros((h, w), np.float32)
    for i, col in enumerate(RAINBOW):
        r1 = R - i * band; r0 = r1 - band
        m = np.clip(np.minimum(d - r0, r1 - d) + 0.5, 0, 1)
        shade = 0.85 + 0.25 * np.clip(1 - np.abs((d - (r0 + r1) / 2) / band * 2), 0, 1)
        rgb += np.array(hexc(col), np.float32)[None, None] * (m * shade)[..., None]
        a = np.maximum(a, m)
    rgb = np.clip(rgb, 0, 255)
    img = Image.fromarray(np.dstack([rgb, a * 235]).astype(np.uint8), 'RGBA')
    return img, (np.pi - ang)  # sweep coordinate 0..pi from the left foot


# ---------------------------------------------------------------- episode model
class Episode:
    def __init__(self):
        self.TL = json.load(open(os.path.join(BUILD, 'timeline.json')))
        self.fps = self.TL['fps']
        self.ev = {}
        for e in self.TL['events']:
            self.ev.setdefault((e['scene'], e['name']), []).append(e)
        S = pickle.load(open(os.path.join(BUILD, 'sprites.pkl'), 'rb'))
        self.S = S
        self.bg = {k: (Image.open(os.path.join(BUILD, f'bg_{k}_back.png')).convert('RGB'),
                       Image.open(os.path.join(BUILD, f'bg_{k}_front.png')).convert('RGBA')) for k in
                   ['intro', 'meadow', 'red', 'ocean', 'yellow', 'forest', 'quiz', 'stage', 'finale']}
        self.rainbow, self.rb_ang = rainbow_img()
        self.rainbow_small = self.rainbow.resize((self.rainbow.width // 2, self.rainbow.height // 2), Image.LANCZOS)
        self.chars = {}
        for n in ORDER:
            im = S['gigi'] if n == 'gigi' else Image.open(os.path.join(HERE, 'assets', f'{n}.png')).convert('RGBA')
            s = HEIGHT[n] * 1.12 / im.height
            self.chars[n] = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
        sh = Image.new('L', (300, 80), 0); ImageDraw.Draw(sh).ellipse((20, 15, 280, 65), fill=120)
        self.shadow = sh.filter(ImageFilter.GaussianBlur(9))
        self.cam = self._camera_track()
        self.q_pos = (W / 2, 520)  # where the answer countdown sits outside the game scene

    # ---- lookups
    def scene_at(self, t):
        for s in self.TL['scenes']:
            if s['t0'] <= t < s['t1']:
                return s
        return self.TL['scenes'][-1]

    def events(self, scene, name):
        return self.ev.get((scene, name), [])

    def last(self, scene, name, t, arg=None):
        best = None
        for e in self.events(scene, name):
            if e['t'] <= t and (arg is None or (e['args'] and e['args'][0] == arg)):
                best = e
        return best

    def line_at(self, t):
        for L in self.TL['lines']:
            if L['t0'] <= t < L['t1']:
                return L
            if L['t0'] > t:
                break
        return None

    def env(self, name, t):
        L = self.line_at(t)
        if not L or (L['who'] != name and L['who'] != 'all'):
            return 0.0
        i = int((t - L['t0']) * self.fps)
        return L['env'][i] if 0 <= i < len(L['env']) else 0.0

    def formation(self, scene):
        if scene['id'] in ('red', 'blue', 'yellow', 'green'):
            return F_RIGHT
        if scene['id'] == 'game':
            return F_GAME
        return F_CENTER

    def _camera_track(self):
        n = int(self.TL['total'] * self.fps) + 2
        xs = np.zeros(n); tx = W / 2
        for f in range(n):
            t = f / self.fps; sc = self.scene_at(t)
            L = self.line_at(t)
            if L and L['who'] in F_CENTER and sc['id'] not in ('game', 'intro'):
                tx = W / 2 + 0.35 * (self.formation(sc)[L['who']][0] - W / 2)
            elif L and L['who'] == 'all':
                tx = W / 2
            xs[f] = tx
        out = np.zeros(n); v = W / 2
        for f in range(n):
            v += (xs[f] - v) * 0.035; out[f] = v
        return out

    # ---- character animation
    def char_state(self, n, t, sc):
        sid = sc['id']; T = t - sc['t0']
        F = self.formation(sc); x, gy = F[n]
        scale = 0.72 if sid == 'game' else 1.0
        idx = ORDER.index(n)
        st = dict(x=x, gy=gy, y=0.0, sx=1.0, sy=1.0, rot=0.0, scale=scale, vis=True, shadow=1.0)
        ph = idx * 1.7
        # idle breathing + sway
        st['sy'] += 0.014 * math.sin(t * 2.6 + ph); st['sx'] -= 0.008 * math.sin(t * 2.6 + ph)
        st['rot'] += 1.6 * math.sin(t * 1.3 + ph)
        # little idle hop every so often
        cyc = (t + ph * 2.3) % 7.5
        if cyc < 0.45:
            p = cyc / 0.45; st['y'] -= 26 * math.sin(math.pi * p)

        if sid == 'intro':
            e = self.last(sid, 'enter', t, n)
            if not e:
                st['vis'] = False; return st
            p = (t - e['t']) / (2.4 if n == 'elly' else 1.3)
            if p < 1:
                side = {'elly': -1, 'rio': 1, 'mia': -1, 'leo': 1, 'gigi': -1}[n]
                x0 = -260 if side < 0 else W + 260
                st['x'] = x0 + (x - x0) * smooth(p)
                if n == 'elly':
                    st['y'] -= abs(math.sin(p * math.pi * 6)) * 22; st['rot'] -= 5 * math.sin(p * math.pi * 6)
                else:
                    st['y'] -= abs(math.sin(p * math.pi * 2)) * 150; st['rot'] += side * -10 * (1 - p)
        a = self.last(sid, 'arrive', t)
        if a:
            p = (t - a['t'] - idx * 0.12) / 2.2
            if p < 1:
                st['x'] = x - 1300 * (1 - smooth(max(0, p)))
                st['y'] -= abs(math.sin(max(0, p) * math.pi * 5)) * 26
                st['rot'] -= 6 * (1 - p)
        r = self.last(sid, 'run', t)
        if r:
            k = t - r['t']; ramp = smooth(k / 0.6)
            st['y'] -= abs(math.sin(k * 9 + idx)) * 34 * ramp
            st['rot'] -= 7 * ramp + 3 * math.sin(k * 9 + idx) * ramp
            st['x'] += 30 * math.sin(k * 0.8 + idx) * ramp
        # talking: squash/stretch with the voice envelope
        en = self.env(n, t)
        if en > 0:
            st['sy'] += 0.055 * en; st['sx'] -= 0.025 * en; st['y'] -= 10 * en
            st['rot'] += 2.5 * en * math.sin(t * 11 + ph)
        # listeners lean toward the speaker
        L = self.line_at(t)
        if L and L['who'] in F and L['who'] != n:
            sx_ = F[L['who']][0]
            w = smooth((t - L['t0']) / 0.3) * smooth((L['t1'] - t) / 0.3)
            st['rot'] -= 3.0 * w * (1 if sx_ > x else -1)
        # jumps
        jumps = []
        for e in self.events(sid, 'jump'):
            if e['args'][0] in ('all', n):
                jumps.append(e['t'] + (idx * 0.07 if e['args'][0] == 'all' else 0))
        for e in self.events(sid, 'hops'):
            if e['args'][0] == n:
                jumps += [e['t'] + k * 0.6 for k in range(4)]
        for e in self.events(sid, 'point'):
            if e['args'][0] == n:
                jumps.append(e['t'])
                k = t - e['t']
                if 0 <= k < 2.2:
                    st['rot'] += 9 * smooth(k / 0.3) * smooth((2.2 - k) / 0.4)
        for j in jumps:
            self._jump(st, t - j)
        tch = self.last(sid, 'touch', t, n)
        if tch:
            k = t - tch['t']
            if k < 1.6:
                w = smooth(k / 0.4) * smooth((1.6 - k) / 0.5)
                st['x'] -= 110 * w; st['rot'] += 12 * w
        sp = self.last(sid, 'splash', t, n)
        if sp:
            k = t - sp['t']
            if k < 1.0:
                st['sy'] -= 0.12 * math.sin(k * 18) * (1 - k); st['sx'] += 0.08 * math.sin(k * 18) * (1 - k)
        d = self.last(sid, 'dance', t)
        if d:
            bt = (t - d['t']) * BPM / 60; ramp = smooth((t - d['t']) / 1.0)
            st['y'] -= abs(math.sin(math.pi * bt)) * 30 * ramp
            st['rot'] += 7 * math.sin(math.pi * bt + (idx % 2) * math.pi) * ramp
            sq = 1 - abs(math.sin(math.pi * bt))
            st['sy'] -= 0.05 * sq * ramp; st['sx'] += 0.04 * sq * ramp
        wv = self.last(sid, 'wave', t)
        if wv:
            k = t - wv['t']
            if k < 4:
                st['rot'] += 11 * math.sin(k * 14 + idx) * smooth(k / 0.3) * smooth((4 - k) / 0.5)
        if st['y'] < 0:
            st['shadow'] = max(0.3, 1 + st['y'] / 260)
        return st

    @staticmethod
    def _jump(st, k, H_=130, dur=0.75):
        if k < 0 or k > dur:
            return
        if k < 0.1:
            p = k / 0.1; st['sy'] -= 0.1 * p; st['sx'] += 0.07 * p
        elif k < 0.62:
            p = (k - 0.1) / 0.52; st['y'] -= H_ * 4 * p * (1 - p); st['sy'] += 0.07; st['sx'] -= 0.04
        else:
            p = (k - 0.62) / (dur - 0.62); s = math.sin(math.pi * p)
            st['sy'] -= 0.1 * s; st['sx'] += 0.07 * s

    def draw_char(self, frame, n, st):
        if not st['vis']:
            return
        spr = self.chars[n]; base = HEIGHT[n] / spr.height * st['scale']
        w = max(2, int(spr.width * base * st['sx'])); h = max(2, int(spr.height * base * st['sy']))
        # shadow
        sw = int(w * 0.85 * st['shadow']); shh = int(34 * st['scale'] * st['shadow'])
        if sw > 4 and shh > 2:
            sh = self.shadow.resize((sw, shh))
            frame.paste((40, 30, 60), (int(st['x'] - sw / 2), int(st['gy'] - shh / 2 - 4)), sh)
        im = spr.resize((w, h), Image.BILINEAR)
        a = st['rot']
        if abs(a) > 0.3:
            im = im.rotate(a, resample=Image.BILINEAR, expand=True)
        r = math.radians(a)
        px = st['x'] - im.width / 2 - math.sin(r) * h / 2
        py = st['gy'] + st['y'] - im.height / 2 - math.cos(r) * h / 2
        frame.paste(im, (int(px), int(py)), im)

    # ---- frame
    def render(self, f):
        t = f / self.fps
        sc = self.scene_at(t); sid = sc['id']; T = t - sc['t0']
        back, front = self.bg[sc['bg']]
        run = self.last(sid, 'run', t)
        if run:
            k = t - run['t']; dist = 900 * max(0, k - 0.3) + 0
            frame = back.copy()
            self.world_back(frame, sc, t)
            fr = front.copy(); fr = Image.fromarray(np.roll(np.asarray(fr), -int(dist) % W, axis=1))
            frame.paste(fr, (0, 0), fr)
        else:
            frame = back.copy()
            self.world_back(frame, sc, t)
            frame.paste(front, (0, 0), front)
        self.world_mid(frame, sc, t)
        for n in ORDER:
            self.draw_char(frame, n, self.char_state(n, t, sc))
        self.world_front(frame, sc, t)
        # camera
        z = 1.0 if sid in ('game',) else 1.0 + 0.05 * smooth(T / 8.0)
        if sid == 'intro' and T < 7:
            z = 1.0
        cx = self.cam[min(f, len(self.cam) - 1)]
        if z > 1.001:
            cw, ch = W / z, H / z
            x0 = clamp(cx - cw / 2, 0, W - cw); y0 = clamp(H * 0.62 - ch * 0.62, 0, H - ch)
            frame = frame.resize((W, H), Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
        self.hud(frame, sc, t)
        self.transition(frame, sc, t)
        return frame

    # ---- world layers
    def world_back(self, fr, sc, t):
        sid = sc['id']; S = self.S
        if sid in ('intro', 'finale', 'rhyme'):
            rng = np.random.default_rng(21)
            for i in range(24):
                x, y = rng.uniform(0, W), rng.uniform(30, 520); ph = rng.uniform(0, 6)
                tw = 0.5 + 0.5 * math.sin(t * 3 + ph)
                paste_c(fr, S['sparkle'], x, y, 0.25 + 0.35 * tw, alpha=0.5 + 0.5 * tw)
        if sid == 'intro':
            paste_c(fr, self.rainbow_small, W / 2, 470, 1.25, alpha=0.35)
        if sid in ('intro', 'rainbow', 'red', 'yellow', 'finale', 'green'):
            for i, (y, sp, s) in enumerate([(150, 18, 0.55), (260, 11, 0.4), (110, 7, 0.32)]):
                x = (i * 700 + t * sp) % (W + 600) - 300
                paste_c(fr, S['cloud'], x, y, s, alpha=0.95)
        if sid == 'rainbow':
            e = self.last(sid, 'rainbow', t)
            if e:
                self.draw_rainbow(fr, (t - e['t']) / 2.5, W / 2, 700, 1.05)
        if sid == 'finale':
            e = self.last(sid, 'rainbow', t)
            p = (t - e['t']) / 2.5 if e else 0
            self.draw_rainbow(fr, p, W / 2, 760, 1.2)
            cols = ['balloon_red', 'balloon_yellow', 'balloon_blue', 'balloon_green']
            for i in range(8):
                y = 900 - ((t * 60 + i * 140) % 1300)
                paste_c(fr, S[cols[i % 4]], (i * 260 + 90) % W + 30 * math.sin(t + i), y, 0.28)
        if sid == 'red':
            rng = np.random.default_rng(22)
            for i in range(10):
                x0, sp, ph = rng.uniform(0, W), rng.uniform(30, 60), rng.uniform(0, 100)
                y = H - ((t * sp + ph * 10) % (H + 200))
                paste_c(fr, S['heart'], x0 + 30 * math.sin(t + i), y, 0.22, alpha=0.6)
        if sid == 'blue':
            # waves
            d = ImageDraw.Draw(fr)
            for k in range(6):
                yb = 440 + k * 55
                pts = [(x, yb + 8 * math.sin(x / 90 + t * 2 + k)) for x in range(0, W + 40, 40)]
                d.line(pts, fill=(200, 235, 255), width=5)
            S2 = S['cloud_blue']; paste_c(fr, S2, 430 + 40 * math.sin(t * 0.3), 170, 0.6)
            self.item_draw(fr, sc, t, 'cloud', S2, 430 + 40 * math.sin(t * 0.3), 170, 0.6, label_dy=100, draw=False)
            # swimming fish
            p = (t * 0.12) % 1
            fx = 120 + 520 * (0.5 - 0.5 * math.cos(2 * math.pi * p))
            fl = Image.Image.transpose(S['fish'], Image.FLIP_LEFT_RIGHT) if math.sin(2 * math.pi * p) < 0 else S['fish']
            self._fish = (fx, 560 + 14 * math.sin(t * 2))
            self.item_draw(fr, sc, t, 'fish', fl, self._fish[0], self._fish[1], 0.42, label_dy=80)
            e = self.last(sid, 'fish_jump', t)
            if e and t - e['t'] < 1.4:
                k = (t - e['t']) / 1.4
                paste_c(fr, S['fish2'], 760 + 300 * k, 600 - 380 * 4 * k * (1 - k), 0.38, rot=60 - 120 * k)
            for i in range(10):
                y = 720 - ((t * 60 + i * 37) % 300)
                paste_c(fr, S['bubble'], 150 + i * 60 + 10 * math.sin(t * 2 + i), y, 0.25 + 0.03 * (i % 3), alpha=0.8)
        if sid == 'yellow':
            d = ImageDraw.Draw(fr); cx, cy = 1650, 175
            for k in range(14):
                a0 = t * 0.3 + k * 2 * math.pi / 14
                pts = [(cx, cy), (cx + 700 * math.cos(a0 - 0.08), cy + 700 * math.sin(a0 - 0.08)), (cx + 700 * math.cos(a0 + 0.08), cy + 700 * math.sin(a0 + 0.08))]
                d.polygon(pts, fill=(255, 241, 170))
            paste_c(fr, S['sun'], cx, cy, 0.55 + 0.02 * math.sin(t * 3), rot=4 * math.sin(t))
        if sid == 'green':
            for i in range(3):
                bf = S['bfly_pink'][int(t * 12 + i) % 4]
                paste_c(fr, bf, (200 + i * 600 + t * 40) % (W + 200) - 100, 250 + 80 * math.sin(t * 1.3 + i), 0.22)
        if sid in ('game', 'rhyme'):
            rng = np.random.default_rng(23)
            for i in range(14):
                x, y, ph = rng.uniform(0, W), rng.uniform(40, 700), rng.uniform(0, 6)
                paste_c(fr, S['star_c'][i % 5], x, y + 15 * math.sin(t + ph), 0.35, rot=(t * 30 + ph * 50) % 360, alpha=0.55)

    def draw_rainbow(self, fr, p, cx, base_y, scale):
        if p <= 0:
            return
        img = self.rainbow
        if p < 1:
            a = np.asarray(img).copy()
            m = self.rb_ang <= smooth(p) * math.pi + 0.02
            a[..., 3] = (a[..., 3] * m).astype(np.uint8)
            img = Image.fromarray(a, 'RGBA')
        im = img.resize((int(img.width * scale), int(img.height * scale)), Image.BILINEAR)
        fr.paste(im, (int(cx - im.width / 2), int(base_y - im.height)), im)

    def item_draw(self, fr, sc, t, name, spr, x, y, s, label_dy=0, label=None, draw=True):
        e = self.last(sc['id'], 'pop', t, name)
        if not e:
            return
        k = t - e['t']; ps = elastic(k / 0.7)
        if draw:
            paste_c(fr, spr, x, y, s * ps)
        if k > 0.3:
            paste_c(fr, pill(label or name, 38, CCOL.get(sc['id'], '#ff4f8b')), x, y + label_dy, out_back((k - 0.3) / 0.4))
        if k < 0.8:
            for j in range(8):
                a = j * math.pi / 4; r = 40 + 260 * k
                paste_c(fr, self.S['sparkle'], x + r * math.cos(a), y + r * math.sin(a), 0.4 * (1 - k / 0.8))

    def world_mid(self, fr, sc, t):
        sid = sc['id']; S = self.S
        if sid == 'red':
            self.item_draw(fr, sc, t, 'apple', S['apple'], 175, 870, 0.55, label_dy=110)
            ce = self.last(sid, 'car_go', t); cx = 380
            if ce:
                k = t - ce['t']
                if k < 3:
                    cx += 160 * math.sin(math.pi * k / 3)
            self.item_draw(fr, sc, t, 'car', S['car'], cx, 900, 0.62, label_dy=105, label='toy car')
            self.item_draw(fr, sc, t, 'flower', S['flower_red'], 640, 780, 0.62, label_dy=-200)
            by = 330 + 18 * math.sin(t * 1.6); te = self.last(sid, 'touch', t)
            if te and 0.3 < t - te['t'] < 2.5:
                k = t - te['t'] - 0.3; by -= 70 * math.exp(-k * 2) * abs(math.cos(k * 7))
            self.item_draw(fr, sc, t, 'balloon', S['balloon_red'], 1170 + 12 * math.sin(t), by, 0.55, label_dy=-170)
        if sid == 'blue':
            self.item_draw(fr, sc, t, 'ball', S['ball_blue'], 320, 905, 0.5, label_dy=95)
            bf = S['bfly_blue'][int(t * 12) % 4]
            self.item_draw(fr, sc, t, 'butterfly', bf, 620 + 120 * math.sin(t * 0.7), 330 + 50 * math.sin(t * 1.6), 0.4, label_dy=90)
            e = self.last(sid, 'splash', t)
            if e and t - e['t'] < 1.3:
                k = t - e['t']; rng = np.random.default_rng(31)
                for j in range(26):
                    vx, vy = rng.uniform(-420, 120), rng.uniform(-700, -350)
                    x = 1220 + vx * k; y = 820 + vy * k + 900 * k * k
                    paste_c(fr, S['bubble'], x, y, 0.22, alpha=1 - k / 1.3)
        if sid == 'yellow':
            self.item_draw(fr, sc, t, 'sunflower', S['sunflower'], 160, 760, 0.62, label_dy=-230)
            self.item_draw(fr, sc, t, 'star', S['star_y'], 470, 250 + 15 * math.sin(t * 2), 0.6, label_dy=110)
            self.item_draw(fr, sc, t, 'banana', S['banana'], 420, 930, 0.6, label_dy=-110)
            self.item_draw(fr, sc, t, 'balloon', S['balloon_yellow'], 700, 380 + 18 * math.sin(t * 1.5), 0.5, label_dy=-160)
        if sid == 'green':
            self.item_draw(fr, sc, t, 'tree', S['trees'][0], 300, 560, 0.75, label_dy=-270)
            self.item_draw(fr, sc, t, 'leaf', S['leaf_g'], 610, 300 + 20 * math.sin(t * 1.4), 0.6, label_dy=80)
            fx, fy = 470, 950
            e = self.last(sid, 'frog_hop', t)
            if e:
                k = t - e['t']
                for j in range(3):
                    kk = k - j * 0.7
                    if 0 <= kk < 0.6:
                        fy -= 120 * 4 * (kk / 0.6) * (1 - kk / 0.6)
                    if kk > 0:
                        fx += 45 * min(1, kk / 0.6)
            self.item_draw(fr, sc, t, 'frog', S['frog'], fx, fy - 40, 0.42, label_dy=-110)
            self.item_draw(fr, sc, t, 'grass', grass_cache(), 190, 1000, 0.9, label_dy=-90)
        if sid == 'game':
            self.cards(fr, sc, t)

    def world_front(self, fr, sc, t):
        sid = sc['id']; S = self.S
        if sid == 'intro':
            for i in range(16):
                y = H + 100 - ((t * (50 + i * 4) + i * 160) % (H + 250))
                paste_c(fr, S['bubble'], (i * 131 + 40 * math.sin(t + i)) % W, y, 0.3 + 0.08 * (i % 4), alpha=0.85)
            for n in ORDER:
                e = self.last(sid, 'enter', t, n)
                if e and 0.6 < t - e['t'] < 4.6:
                    k = t - e['t'] - 0.6
                    x, gy = F_CENTER[n]
                    a = smooth((4.0 - k) / 0.4)
                    paste_c(fr, pill({'elly': 'Elly', 'rio': 'Rio', 'mia': 'Mia', 'leo': 'Leo', 'gigi': 'Gigi'}[n], 46,
                                     {'elly': '#2f9bff', 'rio': '#ff4f5e', 'mia': '#9b5de5', 'leo': '#ff9f1c', 'gigi': '#e0a800'}[n]),
                            x, gy - HEIGHT[n] - 60, out_back(k / 0.45), alpha=a)
        if sid == 'green':
            rng = np.random.default_rng(41)
            for i in range(14):
                x0, sp, ph = rng.uniform(0, W), rng.uniform(50, 90), rng.uniform(0, 2000)
                y = (t * sp + ph) % (H + 200) - 100
                paste_c(fr, S['leaf2'] if i % 2 else S['leaf_g'], x0 + 60 * math.sin(t * 1.2 + i), y, 0.22, rot=(t * 60 + i * 40) % 360)

    def cards(self, fr, sc, t):
        sid = 'game'; S = self.S
        e0 = self.last(sid, 'cards', t)
        if not e0:
            return
        orders = [['apple', 'fish', 'sun', 'frog'], ['sun', 'frog', 'fish', 'apple'],
                  ['frog', 'apple', 'fish', 'sun'], ['apple', 'frog', 'sun', 'fish']]
        sh = [e['t'] for e in self.events(sid, 'shuffle')]
        idx = sum(1 for s in sh if s <= t); idx = min(idx, 3)
        cur = orders[idx]; prev = orders[idx - 1] if idx > 0 else cur
        p = smooth((t - sh[idx - 1]) / 0.8) if idx > 0 else 1
        slots = [330, 750, 1170, 1590]
        spr = {'apple': S['apple'], 'fish': S['fish'], 'sun': S['sun'], 'frog': S['frog']}
        col = {'apple': 'red', 'fish': 'blue', 'sun': 'yellow', 'frog': 'green'}
        ans = self.last(sid, 'answer', t)
        card = card_img()
        for i, name in enumerate(['apple', 'fish', 'sun', 'frog']):
            k0 = t - e0['t'] - i * 0.15
            if k0 < 0:
                continue
            x = slots[prev.index(name)] + (slots[cur.index(name)] - slots[prev.index(name)]) * p
            lift = -math.sin(math.pi * p) * 60 * (1 if i % 2 else -1) if p < 1 else 0
            y = 390 + lift + 8 * math.sin(t * 2 + i)
            s = elastic(k0 / 0.7)
            hl = ans and ans['args'][0] == name and t - ans['t'] < 5.0 and (idx == 0 or ans['t'] > sh[idx - 1])
            if hl:
                k = t - ans['t']
                glow = glow_img(CCOL[col[name]])
                paste_c(fr, glow, x, y, 1.05 + 0.06 * math.sin(k * 8))
                s *= 1.12 + 0.04 * math.sin(k * 8)
            paste_c(fr, card, x, y, s)
            paste_c(fr, spr[name], x, y - 10, s * (0.45 if name != 'sun' else 0.5))
            if hl:
                paste_c(fr, text_img(col[name].upper() + '!', 64, CCOL[col[name]]), x, y + 205, out_back(k / 0.4))
                paste_c(fr, arrow_img(), x, y - 250 - 20 * abs(math.sin(k * 6)), out_back(k / 0.4))

    # ---- HUD
    def hud(self, fr, sc, t):
        sid = sc['id']; S = self.S
        # logo
        e = self.last(sid, 'logo_in', t)
        if e and sid == 'intro':
            k = t - e['t']; out = self.last(sid, 'logo_out', t)
            ko = (t - out['t']) / 0.5 if out else 0
            if ko < 1:
                s = 1 - smooth(ko)
                if s > 0.02:
                    word_letters(fr, 'KiddieTour', 210, None, '#ffffff', W / 2, 420 - 300 * smooth(ko), k, palette=RAINBOW, scale=s)
                    paste_c(fr, pill('Fun learning for little explorers!', 44, '#ff4f8b'), W / 2, 610, out_back((k - 1.2) / 0.5) * s)
        e = self.last(sid, 'title', t)
        if e:
            k = t - e['t']
            if k < 5.0:
                a = smooth((5.0 - k) / 0.5)
                ov = Image.new('RGBA', (W, H), (30, 10, 60, int(90 * a * smooth(k / 0.4))))
                fr.paste(ov, (0, 0), ov)
                paste_c(fr, pill('KiddieTour  -  Episode 2', 48, '#2f9bff'), W / 2, 230, out_back(k / 0.4), alpha=a)
                if a > 0.02:
                    word_letters(fr, "Elly's Colourful", 150, None, '#ffffff', W / 2, 400, k - 0.3, palette=RAINBOW, scale=a)
                    word_letters(fr, 'Adventure!', 150, None, '#ffffff', W / 2, 570, k - 0.9, palette=RAINBOW[::-1], scale=a)
        # big colour word -> corner badge
        cname = sid if sid in CCOL else None
        if cname:
            e = self.last(sid, 'word', t)
            if e:
                first = self.events(sid, 'word')[0]; k = t - first['t']
                m = smooth((k - 3.0) / 0.7)
                cx = W / 2 + (230 - W / 2) * m; cy = 190 + (100 - 190) * m; s = 1 - 0.55 * m
                word_letters(fr, cname.upper(), 230, CCOL[cname], '#ffffff', cx, cy, k, scale=s)
                if e is not first and t - e['t'] < 1.5:
                    k2 = t - e['t']
                    paste_c(fr, text_img(cname.upper() + '!', 200, CCOL[cname]), W / 2, 260, elastic(k2 / 0.6) * smooth((1.5 - k2) / 0.3))
            # counting panel
            counts = self.events(sid, 'count'); spe = self.last(sid, 'spell', t)
            if counts and t >= counts[0]['t']:
                fade = 1 - smooth((t - spe['t']) / 0.4) if spe else 1
                if fade > 0.01:
                    spr = {'red': S['balloon_red'], 'blue': S['fish'], 'yellow': S['star_y'], 'green': S['frog']}[cname]
                    for c in counts:
                        if t >= c['t']:
                            n = c['args'][0]; k = t - c['t']; x = 560 + (n - 1) * 400
                            paste_c(fr, bubble_badge(), x, 215, 0.8 * out_back(k / 0.4) * fade)
                            paste_c(fr, spr, x, 210, 0.3 * elastic(k / 0.6) * fade * (0.8 if cname == 'red' else 1))
                            paste_c(fr, text_img(str(n), 100, CCOL[cname]), x, 370, elastic((k - 0.1) / 0.6) * fade)
            if spe:
                L = next(l for l in self.TL['lines'] if l['t0'] >= spe['t'] - 0.01)
                letters = cname.upper(); n = len(letters)
                dur = (L['t1'] - L['t0']) * 0.72
                k = t - L['t0']; fade = smooth((L['t1'] + 0.8 - t) / 0.4)
                if fade > 0.01 and k > -0.1:
                    f = font(200); step = 175
                    x0 = W / 2 - step * (n - 1) / 2
                    for i, ch in enumerate(letters):
                        ki = k - i * dur / n
                        if ki > 0:
                            paste_c(fr, text_img(ch, 200, CCOL[cname]), x0 + i * step, 250 + 10 * math.sin(t * 4 + i),
                                    elastic(ki / 0.5) * fade, rot=4 * math.sin(t * 3 + i))
        # answer countdown
        for q in self.TL['pauses']:
            if q['t0'] - 0.3 <= t < q['t1'] + 0.4:
                k = t - q['t0']; a = smooth((q['t1'] + 0.4 - t) / 0.4)
                rem = max(1, math.ceil(q['t1'] - t)) if t < q['t1'] else 1
                x, y = self.q_pos
                if sid == 'game':
                    x, y = W / 2, 150
                paste_c(fr, timer_img(clamp(k / (q['t1'] - q['t0']))), x, y, out_back((k + 0.3) / 0.4) * a)
                frac = (q['t1'] - t) % 1
                paste_c(fr, text_img(str(rem), 110, '#ff4f8b'), x, y - 4, (1 + 0.25 * max(0, frac - 0.7) / 0.3) * a)
                if sid != 'game':
                    paste_c(fr, pill('Your turn!', 50, '#ff4f8b'), x, y + 140, out_back((k + 0.1) / 0.4) * a)
        # superstar
        e = self.last(sid, 'stars', t)
        if e and t - e['t'] < 3.5:
            k = t - e['t']; a = smooth((3.5 - k) / 0.4)
            word_letters(fr, 'SUPERSTAR!', 170, None, '#ffffff', W / 2, 250, k, palette=RAINBOW, scale=a)
            for j in range(10):
                ang = j * 2 * math.pi / 10 + k; r = 300 + 200 * smooth(k / 0.8)
                paste_c(fr, S['star_c'][j % 5], W / 2 + r * math.cos(ang) * 1.6, 260 + r * 0.5 * math.sin(ang), 0.7 * a, rot=k * 90)
        # rhyme cards
        if sid == 'rhyme':
            e = self.last(sid, 'rhyme', t)
            if e:
                k = t - e['t']; which = e['args'][0]
                spr = {'red': S['apple'], 'blue': S['fish'], 'yellow': S['sun'], 'green': grass_cache()}
                if which == 'all':
                    for i, c in enumerate(['red', 'blue', 'yellow', 'green']):
                        paste_c(fr, spr[c], 420 + i * 360, 300 + 20 * math.sin(t * 3 + i), 0.42 * elastic((k - i * 0.1) / 0.6))
                    word_letters(fr, 'Colours everywhere!', 110, None, '#ffffff', W / 2, 520 - 400, k, palette=RAINBOW)
                else:
                    paste_c(fr, bubble_badge(), W / 2 - 330, 300, 1.25 * out_back(k / 0.4))
                    paste_c(fr, spr[which], W / 2 - 330, 300 + 12 * math.sin(t * 3), 0.6 * elastic(k / 0.6))
                    word_letters(fr, which.upper(), 200, CCOL[which], '#ffffff', W / 2 + 200, 300, k)
        # finale recap + fun + end logo
        if sid == 'finale':
            for i, c in enumerate(['red', 'blue', 'yellow', 'green']):
                e = self.last(sid, 'recap', t, c)
                if e:
                    k = t - e['t']; x = [290, 700, 1170, 1630][i]
                    y = 120 + (1 - out_back(k / 0.6)) * 600
                    fun = self.last(sid, 'logo_end', t)
                    a = 1 - smooth((t - fun['t']) / 0.4) if fun else 1
                    paste_c(fr, text_img(c.upper(), 104, CCOL[c]), x, y + 8 * math.sin(t * 4 + i), a)
            e = self.last(sid, 'fun', t)
            if e and t - e['t'] < 4.0:
                k = t - e['t']; a = smooth((4.0 - k) / 0.4)
                word_letters(fr, 'Learning is FUN!', 160, None, '#ffffff', W / 2, 330, k, palette=RAINBOW, scale=a)
            e = self.last(sid, 'logo_end', t)
            if e:
                k = t - e['t']
                ov = Image.new('RGBA', (W, H), (255, 255, 255, int(70 * smooth(k / 0.6))))
                fr.paste(ov, (0, 0), ov)
                word_letters(fr, 'KiddieTour', 210, None, '#ffffff', W / 2, 250, k, palette=RAINBOW)
                paste_c(fr, pill('See you next time, little explorers!', 52, '#2f9bff'), W / 2, 430, out_back((k - 1.0) / 0.5))
        # confetti
        for e in self.events(sid, 'confetti'):
            k = t - e['t']
            if 0 <= k < 4.5:
                self.confetti(fr, k, int(e['t'] * 100))

    def confetti(self, fr, k, seed):
        rng = np.random.default_rng(seed); d = ImageDraw.Draw(fr)
        cols = [hexc(c) for c in RAINBOW + ['#ff6fae', '#ffffff']]
        for i in range(140):
            side = i % 2
            x0 = -20 if side == 0 else W + 20; y0 = H * 0.75
            vx = rng.uniform(500, 1400) * (1 if side == 0 else -1); vy = rng.uniform(-1500, -700)
            drag = math.exp(-1.6 * k)
            x = x0 + vx * (1 - drag) / 1.6 + 25 * math.sin(k * 5 + i)
            y = y0 + vy * (1 - drag) / 1.6 + 380 * k * k * 0.5 + 150 * k
            if y > H + 20:
                continue
            a = k * rng.uniform(4, 9) + i; w_, h_ = rng.uniform(8, 16), rng.uniform(16, 28) * abs(math.cos(k * 6 + i))
            ca, sa = math.cos(a), math.sin(a)
            pts = [(x + ca * dx - sa * dy, y + sa * dx + ca * dy) for dx, dy in ((-w_, -h_ / 2), (w_, -h_ / 2), (w_, h_ / 2), (-w_, h_ / 2))]
            d.polygon(pts, fill=cols[i % len(cols)])

    def transition(self, fr, sc, t):
        sid = sc['id']; e = self.last(sid, 'transition', t)
        if e:
            p = smooth((t - e['t']) / max(0.3, sc['t1'] - e['t']))
            self.iris(fr, p, closing=True)
        T = t - sc['t0']
        if sid != 'intro' and T < 0.7:
            self.iris(fr, 1 - smooth(T / 0.7), closing=False)
        if sid == 'intro' and t < 0.6:
            ov = Image.new('RGBA', (W, H), (255, 255, 255, int(255 * (1 - t / 0.6)))); fr.paste(ov, (0, 0), ov)

    def iris(self, fr, p, closing):
        if p <= 0.001:
            return
        R = 1150 * p; d = ImageDraw.Draw(fr)
        cols = RAINBOW[::-1] + ['#ffffff']
        for i, c in enumerate(cols):
            r = R - i * 70
            if r > 0:
                d.ellipse((W / 2 - r, H / 2 - r, W / 2 + r, H / 2 + r), fill=c)
        if p > 0.3:
            paste_c(fr, self.chars['elly'], W / 2, H / 2, 1.1 * smooth((p - 0.3) / 0.5) * (1 if p < 1 else 1))


_C = {}


def grass_cache():
    if 'grass' not in _C:
        c = Canvas(400, 220)
        for k in range(14):
            dx = -170 + k * 26; h = 120 + 80 * math.sin(k * 1.7) ** 2
            col = ['#3fae3a', '#4cc14a', '#36a033', '#56c246'][k % 4]
            c.tube([(200 + dx, 218), (200 + dx * 1.15, 218 - h * 0.6), (200 + dx * 1.35 + 10, 218 - h)], [10, 7, 2], col, gloss=0.2)
        _C['grass'] = trim(c.image())
    return _C['grass']


def card_img():
    if 'card' not in _C:
        im = Image.new('RGBA', (340, 360), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((14, 22, 326, 352), 44, fill=(60, 20, 90, 70))
        d.rounded_rectangle((10, 8, 330, 338), 44, fill='#ffffff', outline='#ffd1f0', width=8)
        _C['card'] = im.filter(ImageFilter.SMOOTH)
    return _C['card']


def glow_img(col):
    key = ('glow', col)
    if key not in _C:
        im = Image.new('RGBA', (520, 540), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((70, 70, 450, 470), 120, fill=hexc(col) + (150,))
        _C[key] = im.filter(ImageFilter.GaussianBlur(26))
    return _C[key]


def arrow_img():
    if 'arrow' not in _C:
        c = Canvas(160, 200)
        c.poly([(80, 195), (5, 105), (50, 105), (50, 10), (110, 10), (110, 105), (155, 105)], '#ff4f8b', bevel=14, gloss=0.5)
        _C['arrow'] = trim(c.image())
    return _C['arrow']


def bubble_badge():
    if 'badge' not in _C:
        c = Canvas(300, 300)
        c.ellipse(150, 150, 140, 140, '#ffffff', gloss=0.4, opacity=0.92)
        _C['badge'] = trim(c.image())
    return _C['badge']


def timer_img(p):
    q = round(p * 40) / 40
    key = ('timer', q)
    if key not in _C:
        im = Image.new('RGBA', (240, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.ellipse((10, 14, 230, 234), fill=(40, 20, 60, 70))
        d.ellipse((10, 8, 230, 228), fill='#ffffff')
        d.arc((22, 20, 218, 216), -90, -90 + 360 * (1 - q), fill='#ffd21f', width=18)
        _C[key] = im
    return _C[key]


def rotate_none():
    return None


# ---------------------------------------------------------------- build steps
def prepare():
    os.makedirs(BUILD, exist_ok=True)
    S = props.build_all()
    for c, h in (('blue', '#2f7de1'), ('green', '#36b23a')):
        S['balloon_' + c] = props.balloon(h)
    pickle.dump(S, open(os.path.join(BUILD, 'sprites.pkl'), 'wb'))
    B = build_backgrounds(S)
    for k, (b, f) in B.items():
        b.save(os.path.join(BUILD, f'bg_{k}_back.png')); f.save(os.path.join(BUILD, f'bg_{k}_front.png'))


def render_chunk(args):
    i, f0, f1, crf = args
    ep = Episode()
    out = os.path.join(BUILD, f'chunk_{i:02d}.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                          '-r', str(ep.fps), '-i', '-', '-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation',
                          '-crf', str(crf), '-pix_fmt', 'yuv420p', '-g', str(ep.fps * 2), out], stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(ep.render(f).tobytes())
        if (f - f0) % 300 == 0:
            print(f'chunk {i}: {f - f0}/{f1 - f0}', flush=True)
    p.stdin.close(); p.wait()
    return out


def main():
    import multiprocessing as mp
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'all'
    if cmd in ('prepare', 'all'):
        prepare()
    if cmd == 'still':
        ep = Episode()
        for ts in sys.argv[2:]:
            ep.render(int(float(ts) * ep.fps)).save(os.path.join(BUILD, f'still_{ts}.png'))
        return
    if cmd in ('video', 'all', 'mux'):
        TL = json.load(open(os.path.join(BUILD, 'timeline.json')))
        nf = int(TL['total'] * TL['fps'])
        crf = int(os.environ.get('KT_CRF', '22'))
        nproc = int(os.environ.get('KT_PROCS', str(os.cpu_count() or 4)))
        nch = nproc * 2
        bounds = [(i, nf * i // nch, nf * (i + 1) // nch, crf) for i in range(nch)]
        if cmd == 'mux':
            outs = [os.path.join(BUILD, f'chunk_{i:02d}.mp4') for i in range(nch)]
        else:
            with mp.Pool(nproc) as pool:
                outs = pool.map(render_chunk, bounds)
        lst = os.path.join(BUILD, 'chunks.txt')
        open(lst, 'w').write(''.join(f"file '{o}'\n" for o in outs))
        final = os.path.join(BUILD, 'KiddieTour_Ep02_Ellys_Colourful_Adventure.mp4')
        dur = f"{nf / TL['fps']:.3f}"
        vbr = os.environ.get('KT_VBR', '1500k')
        base = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', lst]
        venc = ['-c:v', 'libx264', '-preset', 'slow', '-tune', 'animation', '-b:v', vbr, '-pix_fmt', 'yuv420p',
                '-passlogfile', os.path.join(BUILD, 'x264pass')]
        subprocess.run(base + ['-map', '0:v'] + venc + ['-pass', '1', '-f', 'mp4', '/dev/null'], check=True)
        subprocess.run(base + ['-i', os.path.join(BUILD, 'mix.wav'), '-i', os.path.join(BUILD, 'episode02.en.srt'),
                        '-map', '0:v', '-map', '1:a', '-map', '2:s'] + venc + ['-pass', '2', '-c:a', 'aac', '-b:a', '160k',
                        '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng',
                        '-metadata', "title=KiddieTour Episode 2 - Elly's Colourful Adventure",
                        '-movflags', '+faststart', '-t', dur, final], check=True)
        print('wrote', final)


if __name__ == '__main__':
    main()
