"""Static art generation: 3D-style letters, objects, background, characters."""
import io, math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(HERE, "assets")
W, H = 1920, 1080

# Bright, toddler-friendly palette: (face_top, face_bottom, side)
PALETTE = [
    ((255, 92, 92), (226, 28, 52), (150, 10, 30)),      # red
    ((255, 178, 64), (255, 122, 0), (176, 72, 0)),      # orange
    ((255, 232, 74), (255, 190, 0), (190, 120, 0)),     # yellow
    ((120, 230, 110), (40, 180, 60), (18, 110, 40)),    # green
    ((90, 225, 230), (0, 170, 200), (0, 100, 130)),     # teal
    ((110, 170, 255), (40, 100, 240), (20, 50, 160)),   # blue
    ((190, 130, 255), (130, 60, 230), (75, 25, 150)),   # purple
    ((255, 130, 200), (240, 60, 150), (160, 20, 95)),   # pink
]


def font(size, weight=700):
    """Baloo 2 (OFL): rounded, child-friendly, with classic letterforms."""
    f = ImageFont.truetype(os.path.join(ASSETS, "Baloo2.ttf"), size)
    f.set_variation_by_axes([min(800, weight + 100)])
    return f


def vgrad(w, h, top, bottom):
    t = np.linspace(0, 1, h)[:, None, None]
    a = np.array(top, float)[None, None, :] * (1 - t) + np.array(bottom, float)[None, None, :] * t
    return Image.fromarray(np.repeat(a, w, axis=1).astype(np.uint8), "RGB")


def dilate(mask, r):
    return mask.filter(ImageFilter.MaxFilter(r * 2 + 1)) if r > 0 else mask


def text_mask(text, f, pad):
    l, t, r, b = f.getbbox(text)
    m = Image.new("L", (r - l + pad * 2, b - t + pad * 2), 0)
    ImageDraw.Draw(m).text((pad - l, pad - t), text, font=f, fill=255)
    return m


def render_3d(mask, colors, depth=26, outline=14, shadow=True):
    """Turn a shape mask into a glossy, extruded, sticker-outlined 3D-look image."""
    top, bottom, side = colors
    pad = depth + outline + 30
    w, h = mask.size
    base = Image.new("L", (w + pad * 2, h + pad * 2), 0)
    base.paste(mask, (pad, pad))
    W2, H2 = base.size
    # extrusion: stack of offset copies, darker deeper
    ext = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    ext_mask = Image.new("L", (W2, H2), 0)
    for d in range(depth, 0, -1):
        k = 0.55 + 0.45 * (1 - d / depth)
        c = tuple(int(v * k) for v in side) + (255,)
        off = ImageChops.offset(base, int(d * 0.45), d)
        ext.paste(Image.new("RGBA", (W2, H2), c), (0, 0), off)
        ext_mask = ImageChops.lighter(ext_mask, off)
    union = ImageChops.lighter(base, ext_mask)
    out = Image.new("RGBA", (W2, H2), (0, 0, 0, 0))
    if shadow:
        sh = ImageChops.offset(union, 10, 22).filter(ImageFilter.GaussianBlur(14))
        out.paste(Image.new("RGBA", (W2, H2), (40, 30, 80, 110)), (0, 0), sh)
    ol = dilate(union, outline).filter(ImageFilter.GaussianBlur(1.2))
    dark = dilate(union, outline + 4).filter(ImageFilter.GaussianBlur(1.5))
    out.paste(Image.new("RGBA", (W2, H2), (70, 40, 110, 255)), (0, 0), dark)
    out.paste(Image.new("RGBA", (W2, H2), (255, 255, 255, 255)), (0, 0), ol)
    out.alpha_composite(ext)
    # face gradient + bevel
    face = vgrad(W2, H2, top, bottom).convert("RGBA")
    out.paste(face, (0, 0), base)
    inner = base.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.GaussianBlur(4))
    edge = ImageChops.subtract(base, inner)
    out.paste(Image.new("RGBA", (W2, H2), tuple(int(v * 0.8) for v in bottom) + (255,)), (0, 0),
              edge.point(lambda v: int(v * 0.6)))
    # glossy highlight on upper part
    hl = Image.new("L", (W2, H2), 0)
    bb = base.getbbox()
    if bb:
        x0, y0, x1, y1 = bb
        ImageDraw.Draw(hl).ellipse((x0 - (x1 - x0) * 0.2, y0 - (y1 - y0) * 0.55, x1 + (x1 - x0) * 0.2,
                                    y0 + (y1 - y0) * 0.45), fill=120)
    hl = ImageChops.multiply(hl, inner).filter(ImageFilter.GaussianBlur(3))
    out.paste(Image.new("RGBA", (W2, H2), (255, 255, 255, 255)), (0, 0), hl)
    # small specular glints
    if bb:
        g = Image.new("L", (W2, H2), 0)
        gd = ImageDraw.Draw(g)
        gx, gy = x0 + (x1 - x0) * 0.22, y0 + (y1 - y0) * 0.16
        gd.ellipse((gx - 9, gy - 6, gx + 9, gy + 6), fill=230)
        g = ImageChops.multiply(g, inner).filter(ImageFilter.GaussianBlur(1.5))
        out.paste(Image.new("RGBA", (W2, H2), (255, 255, 255, 255)), (0, 0), g)
    # keep letter counters (holes in A, B, O, ...) open so letters stay readable
    from scipy import ndimage
    b = np.asarray(base) > 127
    holes = ndimage.binary_fill_holes(b) & ~b
    holes = ndimage.binary_erosion(holes, iterations=max(3, outline // 3))
    if holes.any():
        hm = Image.fromarray((holes * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2))
        alpha = ImageChops.subtract(out.getchannel("A"), hm)
        rim = ImageChops.subtract(dilate(hm, 3), hm)
        out.paste(Image.new("RGBA", (W2, H2), (255, 255, 255, 255)), (0, 0), ImageChops.multiply(rim, alpha))
        out.putalpha(alpha)
    return out.crop(out.getbbox())


def letter_img(L, idx, size=430):
    return render_3d(text_mask(L, font(size, 700), 10), PALETTE[idx % len(PALETTE)], depth=30, outline=16)


def text3d(text, size, colors, depth=10, outline=8):
    return render_3d(text_mask(text, font(size, 700), 6), colors, depth=depth, outline=outline)


def rainbow_text(text, size, depth=12, outline=9, spacing=-4):
    parts = [text3d(ch, size, PALETTE[i % len(PALETTE)], depth, outline) for i, ch in enumerate(text) if ch != " "]
    f = font(size)
    widths, j = [], 0
    for ch in text:
        widths.append(f.getlength(ch))
    total = int(sum(widths) + 2 * outline + depth + 40)
    hgt = max(p.height for p in parts) + 20
    out = Image.new("RGBA", (total, hgt), (0, 0, 0, 0))
    x, j = 0, 0
    for i, ch in enumerate(text):
        if ch != " ":
            p = parts[j]; j += 1
            out.alpha_composite(p, (int(x + widths[i] / 2 - p.width / 2 + outline + 10), hgt - p.height - 10))
        x += widths[i] + spacing
    return out.crop(out.getbbox())


# ---------------------------------------------------------------- objects
def svg_img(code, size):
    import cairosvg
    png = cairosvg.svg2png(url=os.path.join(ASSETS, "svg", f"{code}.svg"), output_width=size, output_height=size)
    return Image.open(io.BytesIO(png)).convert("RGBA")


def shade3d(img, outline=12):
    """Add volume shading, a white sticker outline and a soft drop shadow."""
    w, h = img.size
    pad = outline + 40
    a = img.getchannel("A")
    yy, xx = np.mgrid[0:h, 0:w]
    d = ((xx - w * 0.3) ** 2 + (yy - h * 0.25) ** 2) ** 0.5 / (0.95 * max(w, h))
    light = np.clip(1.28 - 0.55 * d, 0.72, 1.28)
    rgb = np.asarray(img.convert("RGB")).astype(float) * light[:, :, None]
    shaded = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert("RGBA")
    shaded.putalpha(a)
    big = Image.new("RGBA", (w + pad * 2, h + pad * 2), (0, 0, 0, 0))
    m = Image.new("L", big.size, 0); m.paste(a, (pad, pad))
    sh = ImageChops.offset(m, 10, 20).filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.45))
    big.paste(Image.new("RGBA", big.size, (40, 30, 80, 255)), (0, 0), sh)
    big.paste(Image.new("RGBA", big.size, (255, 255, 255, 255)), (0, 0),
              dilate(m.point(lambda v: 255 if v > 100 else 0), outline).filter(ImageFilter.GaussianBlur(1.2)))
    big.alpha_composite(shaded, (pad, pad))
    return big


def draw_ball(S):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cols = [(255, 70, 70), (255, 255, 255), (60, 140, 255), (255, 220, 40), (60, 200, 90), (255, 255, 255)]
    for i, c in enumerate(cols):
        d.pieslice((8, 8, S - 8, S - 8), i * 60 - 90, (i + 1) * 60 - 90, fill=c)
    d.ellipse((S * 0.42, S * 0.42, S * 0.58, S * 0.58), fill=(255, 255, 255), outline=(220, 220, 220), width=4)
    d.ellipse((8, 8, S - 8, S - 8), outline=(90, 60, 120), width=10)
    return im


def draw_juice(S):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    # straw
    d.line((S * 0.58, S * 0.30, S * 0.72, S * 0.04), fill=(255, 80, 120), width=int(S * 0.05))
    d.line((S * 0.72, S * 0.04, S * 0.84, S * 0.06), fill=(255, 80, 120), width=int(S * 0.05))
    glass = [(S * 0.24, S * 0.22), (S * 0.76, S * 0.22), (S * 0.70, S * 0.94), (S * 0.30, S * 0.94)]
    d.polygon(glass, fill=(225, 245, 255, 230), outline=(120, 170, 210), width=8)
    juice = [(S * 0.265, S * 0.34), (S * 0.735, S * 0.34), (S * 0.69, S * 0.90), (S * 0.31, S * 0.90)]
    d.polygon(juice, fill=(255, 150, 20))
    d.ellipse((S * 0.265, S * 0.31, S * 0.735, S * 0.37), fill=(255, 190, 70))
    d.rectangle((S * 0.32, S * 0.42, S * 0.37, S * 0.82), fill=(255, 215, 150))  # shine
    # orange slice on rim
    cx, cy, r = S * 0.25, S * 0.24, S * 0.14
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(255, 140, 0))
    d.ellipse((cx - r * 0.8, cy - r * 0.8, cx + r * 0.8, cy + r * 0.8), fill=(255, 200, 80))
    for k in range(8):
        a = k * math.pi / 4
        d.line((cx, cy, cx + math.cos(a) * r * 0.8, cy + math.sin(a) * r * 0.8), fill=(255, 245, 200), width=4)
    return im


def draw_xylophone(S):
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(S * 0.06, S * 0.30), (S * 0.94, S * 0.40), (S * 0.94, S * 0.46), (S * 0.06, S * 0.36)], fill=(150, 90, 50))
    d.polygon([(S * 0.06, S * 0.72), (S * 0.94, S * 0.64), (S * 0.94, S * 0.70), (S * 0.06, S * 0.78)], fill=(150, 90, 50))
    cols = [(240, 50, 60), (255, 140, 0), (255, 215, 0), (60, 190, 80), (30, 170, 220), (70, 90, 230), (160, 70, 220), (240, 80, 170)]
    n = len(cols); bw = S * 0.8 / n
    for i, c in enumerate(cols):
        x = S * 0.1 + i * bw
        top = S * (0.20 + 0.025 * i); bot = S * (0.86 - 0.025 * i)
        d.rounded_rectangle((x + 3, top, x + bw - 5, bot), radius=10, fill=c, outline=(90, 50, 110), width=4)
        d.ellipse((x + bw / 2 - 7, top + 20, x + bw / 2 + 5, top + 32), fill=(240, 240, 240))
        d.ellipse((x + bw / 2 - 7, bot - 32, x + bw / 2 + 5, bot - 20), fill=(240, 240, 240))
    # mallets
    for x0, y0, x1, y1 in [(S * 0.55, S * 0.98, S * 0.80, S * 0.62), (S * 0.68, S * 0.99, S * 0.95, S * 0.70)]:
        d.line((x0, y0, x1, y1), fill=(200, 150, 90), width=10)
        d.ellipse((x1 - 22, y1 - 22, x1 + 22, y1 + 22), fill=(255, 80, 120), outline=(120, 30, 70), width=4)
    return im


def object_img(art, size=420):
    kind, val = art
    if kind == "svg":
        img = svg_img(val, size)
    else:
        S = size * 2
        img = {"ball": draw_ball, "juice": draw_juice, "xylophone": draw_xylophone}[val](S).resize((size, size), Image.LANCZOS)
    return shade3d(img)


# ---------------------------------------------------------------- characters
def character(name, height):
    im = Image.open(os.path.join(ASSETS, f"{name}.png")).convert("RGBA")
    return im.resize((int(im.width * height / im.height), height), Image.LANCZOS)


# ---------------------------------------------------------------- background
def cloud(w):
    h = int(w * 0.55)
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    for cx, cy, r in [(0.25, 0.65, 0.22), (0.45, 0.45, 0.3), (0.68, 0.55, 0.24), (0.82, 0.7, 0.16), (0.5, 0.72, 0.25)]:
        d.ellipse(((cx - r) * w, cy * h - r * w, (cx + r) * w, cy * h + r * w), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(2))
    im = vgrad(w, h, (255, 255, 255), (220, 232, 250)).convert("RGBA")
    im.putalpha(m.point(lambda v: int(v * 0.95)))
    return im


def tree(w, h, alpha_letters=False, seed=0):
    rnd = random.Random(seed)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    tw = w * 0.16
    d.polygon([(w / 2 - tw / 2, h), (w / 2 + tw / 2, h), (w / 2 + tw * 0.32, h * 0.45), (w / 2 - tw * 0.32, h * 0.45)], fill=(140, 85, 45))
    d.line((w / 2, h * 0.65, w * 0.32, h * 0.42), fill=(140, 85, 45), width=int(tw * 0.35))
    d.line((w / 2, h * 0.62, w * 0.68, h * 0.40), fill=(140, 85, 45), width=int(tw * 0.35))
    blobs = [(0.5, 0.30, 0.34), (0.26, 0.40, 0.24), (0.74, 0.40, 0.24), (0.36, 0.18, 0.22), (0.64, 0.18, 0.22), (0.5, 0.12, 0.2)]
    for cx, cy, r in blobs:
        d.ellipse(((cx - r) * w, cy * h - r * w, (cx + r) * w, cy * h + r * w), fill=(46, 160, 70))
    for cx, cy, r in blobs:
        r2 = r * 0.8
        d.ellipse(((cx - r2) * w - r * w * 0.1, cy * h - r2 * w - r * w * 0.15, (cx + r2) * w - r * w * 0.1, cy * h + r2 * w - r * w * 0.15), fill=(80, 195, 90))
    if alpha_letters:
        f = font(int(w * 0.075), 700)
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        spots = []
        while len(spots) < 26:
            x, y = rnd.uniform(0.1, 0.9) * w, rnd.uniform(0.02, 0.6) * h
            inside = any(((x / w - cx) ** 2 + ((y - cy * h) / w) ** 2) < (r * 0.85) ** 2 for cx, cy, r in blobs)
            if inside and all((x - a) ** 2 + (y - b) ** 2 > (w * 0.085) ** 2 for a, b in spots):
                spots.append((x, y))
        for i, (x, y) in enumerate(spots):
            c = PALETTE[i % len(PALETTE)][1]
            r = w * 0.042
            d.ellipse((x - r, y - r, x + r, y + r), fill=c, outline=(255, 255, 255), width=4)
            d.text((x, y), letters[i], font=f, fill=(255, 255, 255), anchor="mm")
    return im


def background():
    bg = vgrad(W, H, (110, 200, 255), (215, 242, 255)).convert("RGBA")
    # rainbow
    rb = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(rb)
    cols = [(255, 80, 80), (255, 160, 50), (255, 230, 70), (90, 210, 100), (70, 170, 255), (130, 100, 240), (190, 110, 230)]
    cx, cy, R, bw = 960, 900, 900, 34
    for i, c in enumerate(cols):
        r = R - i * bw
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c + (150,))
    r = R - len(cols) * bw
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(0, 0, 0, 0))
    rb = rb.filter(ImageFilter.GaussianBlur(3))
    bg.alpha_composite(rb)
    # hills
    d = ImageDraw.Draw(bg)
    d.ellipse((-400, 640, 1000, 1300), fill=(120, 205, 110))
    d.ellipse((800, 620, 2400, 1320), fill=(105, 195, 100))
    d.ellipse((300, 700, 1700, 1400), fill=(135, 215, 115))
    bg.alpha_composite(vgrad(W, 260, (150, 225, 120), (95, 190, 80)).convert("RGBA"), (0, 820))
    # side trees
    for x, y, w, s in [(-60, 380, 360, 1), (1630, 390, 340, 2), (330, 560, 200, 3), (1420, 570, 190, 4)]:
        t = tree(w, int(w * 1.35), seed=s)
        bg.alpha_composite(t, (x, y))
    # flowers along the ground
    rnd = random.Random(7)
    flowers = [svg_img(c, 64) for c in ("1f33c", "1f337", "1f33b")]
    for i in range(44):
        f = flowers[i % 3]
        s = rnd.randint(44, 78)
        f2 = f.resize((s, s), Image.LANCZOS)
        bg.alpha_composite(f2, (rnd.randint(-20, W - 40), rnd.randint(860, 1040)))
    return bg


def alphabet_tree():
    return tree(640, 720, alpha_letters=True, seed=11)


def balloon(color, w=70):
    h = int(w * 1.25)
    im = Image.new("RGBA", (w, h + 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line((w / 2, h, w / 2 + 6, h + 40, w / 2 - 6, h + 75, w / 2, h + 108), fill=(255, 255, 255, 220), width=2)
    d.ellipse((0, 0, w, h), fill=color + (240,))
    d.polygon([(w / 2 - 8, h + 6), (w / 2 + 8, h + 6), (w / 2, h - 4)], fill=color + (240,))
    d.ellipse((w * 0.2, h * 0.14, w * 0.4, h * 0.38), fill=(255, 255, 255, 140))
    return im


def star_shape(r, color=(255, 230, 80), points=5):
    S = int(r * 2 + 4)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    pts = []
    for i in range(points * 2):
        a = -math.pi / 2 + i * math.pi / points
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((S / 2 + rr * math.cos(a), S / 2 + rr * math.sin(a)))
    ImageDraw.Draw(im).polygon(pts, fill=color + (255,), outline=(255, 255, 255, 255))
    return im


def glow(r, color=(255, 255, 255), strength=200):
    S = r * 2
    m = Image.new("L", (S, S), 0)
    ImageDraw.Draw(m).ellipse((r * 0.25, r * 0.25, S - r * 0.25, S - r * 0.25), fill=strength)
    m = m.filter(ImageFilter.GaussianBlur(r * 0.25))
    im = Image.new("RGBA", (S, S), color + (255,))
    im.putalpha(m)
    return im


def rounded_panel(w, h, r=40, fill=(255, 255, 255, 150), outline=None, width=0):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), radius=r, fill=fill, outline=outline, width=width)
    return im


def block(L, idx, s=96):
    """A 3D toy alphabet block."""
    top, bottom, side = PALETTE[idx % len(PALETTE)]
    dpt = int(s * 0.18)
    im = Image.new("RGBA", (s + dpt + 8, s + dpt + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.polygon([(dpt, 0), (s + dpt, 0), (s, dpt), (0, dpt)], fill=tuple(min(255, int(v * 1.15)) for v in top))
    d.polygon([(s + dpt, 0), (s + dpt, s), (s, s + dpt), (s, dpt)], fill=side)
    face = vgrad(s, s, top, bottom).convert("RGBA")
    im.alpha_composite(face, (0, dpt))
    d.rectangle((0, dpt, s - 1, s + dpt - 1), outline=(255, 255, 255), width=5)
    d.text((s / 2, dpt + s / 2 + 2), L, font=font(int(s * 0.72), 700), fill=(255, 255, 255), anchor="mm",
           stroke_width=4, stroke_fill=tuple(int(v * 0.6) for v in side))
    return im
