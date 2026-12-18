"""QuantRadaar app promo: frame-by-frame compositor (Pillow) with 12 motion effects.
Usage: quant.py <out_video_only.mp4> [--preview] [--from T --to T]"""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
import v2text as T

S = os.path.dirname(os.path.abspath(__file__))
Q = os.path.join(S, "q")
FF = os.path.join(S, "bin", "ffmpeg")
HAM = os.path.expanduser("~/Desktop/Elyas/QuantRadaar/2-Video/Video/Ham.mp4")
R2 = os.path.expanduser("~/Desktop/ScreenRecording_10-15-2026 11-34-47_1.MP4")
R3 = os.path.expanduser("~/Desktop/ScreenRecording_10-15-2026 11-37-56_1.MP4")
OUT = sys.argv[1]
PREVIEW = "--preview" in sys.argv
W, H, FPS, NF = 1080, 1920, 25, 542
DUR = NF / FPS
BW, BH = 1296, 2304            # HAM decoded at 1.2x for crisp zooms
SW, SH = 1080, 2336            # screen recordings (1284x2778 aspect)
T.init(os.path.join(S, "fonts", "ProximaNova-Bold.otf"))

def arg(name, default):
    return float(sys.argv[sys.argv.index(name) + 1]) if name in sys.argv else default
T0, T1 = arg("--from", 0.0), arg("--to", DUR)

# ---------------- helpers ----------------
def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease(p):
    return 1 - (1 - clamp(p)) ** 3

def smooth(p):
    p = clamp(p)
    return p * p * (3 - 2 * p)

def lerp(a, b, p):
    return a + (b - a) * p

class Pipe:
    """Sequential raw-frame reader; get(i) with non-decreasing i."""
    def __init__(self, path, ss, w, h, slow=1.0):
        self.args = [FF, "-v", "error", "-ss", str(ss), "-i", path, "-vf",
                     f"setpts={slow}*PTS,fps={FPS},scale={w}:{h}:flags=lanczos,format=rgb24", "-f", "rawvideo", "-"]
        self.w, self.h, self.p, self.idx, self.cur = w, h, None, -1, None

    def get(self, i):
        if self.p is None:
            self.p = subprocess.Popen(self.args, stdout=subprocess.PIPE)
        n = self.w * self.h * 3
        while self.idx < i:
            buf = self.p.stdout.read(n)
            if len(buf) < n:
                break
            self.cur = Image.frombytes("RGB", (self.w, self.h), buf)
            self.idx += 1
        return self.cur

def rounded_mask(size, r):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=255)
    return m

def shadow_of(mask, blur, opacity, grow=0):
    pad = blur * 3
    m = Image.new("L", (mask.width + 2 * pad, mask.height + 2 * pad), 0)
    m.paste(mask, (pad, pad))
    if grow:
        m = m.filter(ImageFilter.MaxFilter(grow * 2 + 1))
    m = m.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * opacity))
    sh = Image.new("RGBA", m.size, (0, 0, 0, 0))
    sh.putalpha(m)
    return sh, pad

def fade_alpha(img, a):
    if a >= 1:
        return img
    img = img.copy()
    img.putalpha(img.getchannel("A").point(lambda v: int(v * a)))
    return img

def place(canvas, img, cx, cy, e=1.0, rise=50, scale0=0.9, size_ref=60):
    """Paste RGBA centred at (cx,cy) with blur-rise-scale entry e (0..1)."""
    if e <= 0:
        return
    if e < 1:
        s = lerp(scale0, 1.0, e)
        img = img.resize((max(1, int(img.width * s)), max(1, int(img.height * s))), Image.BILINEAR)
        img = T.enter(img, size_ref, e)
    canvas.alpha_composite(img, (int(cx - img.width / 2), int(cy - img.height / 2 + (1 - e) * rise)))

def glass(canvas, box, r=44, e=1.0, tint=0.13):
    """Frosted-glass panel sampled from what is already on the canvas."""
    if e <= 0:
        return
    x0, y0, x1, y1 = box
    dy = int((1 - e) * 40)
    y0, y1 = y0 + dy, y1 + dy
    size = (x1 - x0, y1 - y0)
    region = canvas.crop((x0, y0, x1, y1)).convert("RGB").filter(ImageFilter.GaussianBlur(26))
    region = Image.blend(region, Image.new("RGB", size, (200, 215, 255)), tint)
    m = rounded_mask(size, r)
    sh, pad = shadow_of(m, 24, 0.45 * e)
    canvas.alpha_composite(sh, (x0 - pad, y0 - pad + 10))
    panel = region.convert("RGBA")
    panel.putalpha(m.point(lambda v: int(v * e)))
    ImageDraw.Draw(panel).rounded_rectangle((1, 1, size[0] - 2, size[1] - 2), r,
                                            outline=(255, 255, 255, int(85 * e)), width=2)
    canvas.alpha_composite(panel, (x0, y0))

# ---------------- static assets ----------------
def dark_bg():
    y = np.linspace(0, 1, H)[:, None]
    x = np.linspace(-1, 1, W)[None, :]
    base = np.stack([lerp(8, 16, y), lerp(12, 22, y), lerp(26, 46, y)], -1) * np.ones((1, W, 1))
    glow = np.exp(-((x * 0.9) ** 2 + ((y - 0.32) * 2.2) ** 2) * 2.2)[..., None] * np.array([30, 55, 120])
    return Image.fromarray(np.clip(base + glow, 0, 255).astype(np.uint8))

BG = dark_bg()

def couch_mask():
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(0, 1300), (60, 1260), (150, 830), (300, 785), (780, 785), (930, 805),
                               (1010, 1010), (1080, 1270), (1080, 1920), (0, 1920)], fill=255)
    return m.filter(ImageFilter.GaussianBlur(10))

COUCH = couch_mask()

def gradient_text(word, size, style="grad"):
    return T.sprite(word, size, style)[0]

# cover story masthead
def masthead():
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    word, size = "QUANTRADAR", 210
    while T.text_width(word, size) > 1000:
        size -= 4
    img, pad = T.sprite(word, size, "grad", shadow=False)
    lay.alpha_composite(img, (int(540 - img.width / 2), 150 - pad))
    sub = T.sprite("AI  ·  SAYI 01  ·  KASIM 2026  ·  YAPAY ZEKÂ İLE PİYASA ANALİZİ", 30, "soft", shadow=False)[0]
    sub = fade_alpha(sub, 0.85)
    lay.alpha_composite(sub, (int(540 - sub.width / 2), 150 + int(size * 1.08)))
    d = ImageDraw.Draw(lay)
    d.rectangle((34, 34, W - 35, H - 35), outline=(255, 255, 255, 150), width=3)
    return lay

MAST = masthead()

def wall_strip(style, size=200, gap=90):
    word = "ÜCRETLİ"
    f = T.font(size)
    ww = int(T.text_width(word, size)) + gap
    reps = 4
    m = Image.new("L", (ww * reps, int(size * 1.3)), 0)
    d = ImageDraw.Draw(m)
    for i in range(reps):
        if style == "outline":
            d.text((i * ww, 0), word, font=f, fill=0, stroke_width=4, stroke_fill=255)
        else:
            d.text((i * ww, 0), word, font=f, fill=255)
    if style == "outline":
        fill = Image.new("RGB", m.size, (255, 255, 255))
        m = m.point(lambda v: int(v * 0.4))
    else:
        fill = T.gradient_fill(m.width, m.height, size * 0.2, size * 1.05)
        m = m.point(lambda v: int(v * 0.9))
    img = Image.new("RGBA", m.size, (0, 0, 0, 0))
    img.paste(fill, (0, 0), m)
    return img, ww

WALL = {s: wall_strip(s) for s in ("fill", "outline")}

def card_from(still, box, width, r=26):
    img = Image.open(os.path.join(Q, "st", still)).convert("RGB").crop(box)
    img = img.resize((width, int(img.height * width / img.width)), Image.LANCZOS)
    m = rounded_mask(img.size, r)
    sh, pad = shadow_of(m, 22, 0.6)
    out = Image.new("RGBA", sh.size, (0, 0, 0, 0))
    out.alpha_composite(sh, (0, 12))
    c = img.convert("RGBA")
    c.putalpha(m)
    ImageDraw.Draw(c).rounded_rectangle((0, 0, c.width - 1, c.height - 1), r, outline=(255, 255, 255, 60), width=2)
    out.alpha_composite(c, (pad, pad))
    return out

# (sprite, cx, cy, t_in, phase, angle) — behind / in front of the speaker
CARDS_BEHIND = [(card_from("r2_12.png", (60, 500, 1220, 1000), 410), 232, 470, 2.45, 0.0, 4),
                (card_from("r3_0.png", (60, 820, 1220, 1480), 380), 862, 540, 2.70, 1.7, -4)]
CARDS_FRONT = [(card_from("r2_12.png", (60, 1080, 1220, 1700), 420), 258, 1650, 4.12, 0.9, -3),
               (card_from("r2_24.png", (60, 1960, 1200, 2480), 430), 828, 1700, 4.40, 2.4, 3)]

def screen_wall():
    stills = ["r2_12.png", "r2_16.png", "r3_0.png", "r2_24.png", "r3_64.png", "r3_152.png"]
    tw, gap = 330, 26
    th = int(tw * SH / SW)
    tiles = []
    for s in stills:
        im = Image.open(os.path.join(Q, "st", s)).convert("RGB").resize((tw, th), Image.LANCZOS)
        im = Image.blend(im, Image.new("RGB", im.size, (6, 10, 22)), 0.35).convert("RGBA")
        im.putalpha(rounded_mask(im.size, 24))
        tiles.append(im)
    rows = 4
    wall = Image.new("RGBA", (3 * tw + 2 * gap, rows * (th + gap)), (0, 0, 0, 0))
    k = 0
    for r in range(rows):
        for c in range(3):
            off = (th // 2) if c == 1 else 0
            wall.alpha_composite(tiles[k % len(tiles)], (c * (tw + gap), r * (th + gap) - off))
            k += 1
    return wall

SWALL = screen_wall()

def series(n=240, seed=7):
    rng = np.random.default_rng(seed)
    x = np.linspace(0, 1, n)
    y = 0.12 + 0.62 * x ** 1.3 + 0.05 * np.sin(17 * x) + 0.035 * np.sin(43 * x + 1) + rng.normal(0, 0.008, n).cumsum() * 0.15
    return x, np.clip(y, 0.02, 0.98)

SER = series()

def draw_chart(canvas, box, prog, glow=True, line_w=7):
    """Green line chart growing left->right inside box, prog 0..1."""
    x0, y0, x1, y1 = box
    xs, ys = SER
    k = max(2, int(len(xs) * clamp(prog)))
    pts = [(x0 + (x1 - x0) * xs[i], y1 - (y1 - y0) * ys[i]) for i in range(k)]
    lay = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for g in range(1, 5):  # grid
        gy = y0 + (y1 - y0) * g / 5
        d.line((x0, gy, x1, gy), fill=(255, 255, 255, 18), width=1)
    fill = Image.new("L", canvas.size, 0)
    ImageDraw.Draw(fill).polygon(pts + [(pts[-1][0], y1), (pts[0][0], y1)], fill=255)
    grad = Image.new("L", (1, canvas.size[1]))
    for yy in range(canvas.size[1]):
        grad.putpixel((0, yy), int(110 * clamp(1 - (yy - y0) / max(1, (y1 - y0)))))
    fill = ImageChops.multiply(fill, grad.resize(canvas.size))
    green = Image.new("RGBA", canvas.size, (34, 214, 141, 255))
    green.putalpha(fill)
    lay.alpha_composite(green)
    if glow:
        gl = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
        ImageDraw.Draw(gl).line(pts, fill=(34, 214, 141, 200), width=line_w * 4, joint="curve")
        lay.alpha_composite(gl.filter(ImageFilter.GaussianBlur(line_w * 2)))
    ImageDraw.Draw(lay).line(pts, fill=(60, 235, 160, 255), width=line_w, joint="curve")
    ex, ey = pts[-1]
    rr = line_w * 1.6
    ImageDraw.Draw(lay).ellipse((ex - rr, ey - rr, ex + rr, ey + rr), fill=(220, 255, 236, 255))
    canvas.alpha_composite(lay)

def chart_screen(p):
    """App-style chart screen (SW x SH) for the phone, growth progress p."""
    img = Image.new("RGBA", (SW, SH), (12, 16, 24, 255))
    d = ImageDraw.Draw(img)
    d.text((70, 150), "BTC / USDT", font=T.font(64), fill=(255, 255, 255, 255))
    price = 78000 + 3279 * ease(p)
    d.text((70, 250), f"${price:,.0f}", font=T.font(110), fill=(60, 235, 160, 255))
    d.text((70, 395), f"+{4.2 * ease(p):.2f}%  ·  1G", font=T.font(48), fill=(140, 160, 190, 255))
    for i, lab in enumerate(["15D", "1S", "4S", "1G", "1H"]):
        x = 70 + i * 190
        if lab == "1G":
            d.rounded_rectangle((x - 20, 1720, x + 120, 1800), 30, fill=(40, 90, 200, 255))
        d.text((x, 1735), lab, font=T.font(44), fill=(220, 230, 250, 255))
    draw_chart(img, (40, 560, SW - 40, 1600), p, line_w=10)
    return img.convert("RGB")

def phone(screen, sw):
    """iPhone-style mockup around a screen image, screen width sw."""
    sw = max(40, int(sw))
    sh = int(sw * SH / SW)
    b = max(4, int(sw * 0.045))
    ow, oh = sw + 2 * b, sh + 2 * b
    body = Image.new("RGBA", (ow, oh), (0, 0, 0, 0))
    om = rounded_mask((ow, oh), int(sw * 0.16))
    frame = Image.new("RGBA", (ow, oh), (20, 21, 26, 255))
    frame.putalpha(om)
    ImageDraw.Draw(frame).rounded_rectangle((1, 1, ow - 2, oh - 2), int(sw * 0.16), outline=(92, 96, 108, 255), width=max(2, b // 4))
    body.alpha_composite(frame)
    scr = screen.resize((sw, sh), Image.BILINEAR).convert("RGBA")
    scr.putalpha(rounded_mask((sw, sh), int(sw * 0.13)))
    body.alpha_composite(scr, (b, b))
    iw, ih = int(sw * 0.3), int(sw * 0.085)
    ImageDraw.Draw(body).rounded_rectangle((ow / 2 - iw / 2, b + sw * 0.03, ow / 2 + iw / 2, b + sw * 0.03 + ih), ih / 2, fill=(0, 0, 0, 255))
    sh_img, pad = shadow_of(om, max(6, int(sw * 0.06)), 0.7)
    out = Image.new("RGBA", sh_img.size, (0, 0, 0, 0))
    out.alpha_composite(sh_img, (0, int(sw * 0.03)))
    out.alpha_composite(body, (pad, pad))
    return out, pad + b

# ---------------- per-frame sources ----------------
ham = Pipe(HAM, 0, BW, BH)
rec_home = Pipe(R2, 12.0, SW, SH)
rec_score = Pipe(R3, 0.0, SW, SH)
rec_qr = Pipe(R3, 53.98, SW, SH, slow=1.33)  # QR AI screen lasts ~1.9 s in the recording
_mask_cache = {}

def person(n):
    if n not in _mask_cache:
        _mask_cache.clear()
        _mask_cache[n] = Image.open(os.path.join(Q, "mask", f"{n + 1:04d}.png")).convert("L").resize((W, H))
    return _mask_cache[n]

def ham_view(n, z=1.0, cy=0.42, couch=True):
    """HAM frame + matching alpha (person [+ couch]) after a centred zoom z."""
    src = ham.get(n)
    bw = 1 / z
    left = clamp(0.5 - bw / 2, 0, 1 - bw)
    top = clamp(cy - bw / 2, 0, 1 - bw)
    rgb = src.crop((int(left * BW), int(top * BH), int((left + bw) * BW), int((top + bw) * BH))).resize((W, H), Image.LANCZOS)
    a = person(n)
    if couch:
        a = ImageChops.lighter(a, COUCH)
    a = a.crop((int(left * W), int(top * H), int((left + bw) * W), int((top + bw) * H))).resize((W, H), Image.BILINEAR)
    return rgb, a

def blurred_bg(n):
    rgb, _ = ham_view(n, 1.04)
    small = rgb.resize((270, 480), Image.BILINEAR).filter(ImageFilter.GaussianBlur(6))
    return Image.blend(small, Image.new("RGB", small.size, (6, 10, 24)), 0.55).resize((W, H), Image.BILINEAR).convert("RGBA")

def over_person(bg, n, z, couch=True):
    rgb, a = ham_view(n, z, couch=couch)
    out = bg.copy()
    out.paste(rgb, (0, 0), a)
    return out

# ---------------- segments ----------------
def seg_cover(n, t):
    z = lerp(1.08, 1.0, ease(t / 1.5))
    bg = BG.convert("RGBA")
    e = ease(t / 0.35)
    bg.alpha_composite(T.enter(MAST.copy(), 70, e) if e < 1 else MAST)
    out = over_person(bg, n, z)
    T.draw_block(out, (0.0, 9, [(70, None, [("quantradar", 0.0), ("ai", 0.58)]),
                                (124, "grad", [("ücretli", 0.74), ("mi?", 1.36)])]), t, 540, 1470)
    return out

def seg_wall(n, t):
    bg = BG.convert("RGBA")
    k = t - 1.42
    for r in range(9):
        img, ww = WALL["fill" if r % 2 else "outline"]
        dirn = 1 if r % 2 else -1
        x = -((r * 173 + dirn * k * 240) % ww) - ww * 0.5
        bg.alpha_composite(img, (int(x), int(-60 + r * 236)))
    bg = Image.alpha_composite(bg, Image.new("RGBA", (W, H), (6, 10, 24, 70)))
    out = over_person(bg, n, lerp(1.0, 1.03, (t - 1.5) / 0.8))
    T.draw_block(out, (0.0, 9, [(70, None, [("evet", 1.58)]), (124, "grad", [("ücretli.", 1.74)])]), t, 540, 1470)
    return out

def card_state(t, tin):
    e = ease((t - tin) / 0.42)
    x = 1 - smooth((t - 5.92) / 0.2)  # exit before the app section
    return e, x

def draw_card(canvas, c, t):
    img, cx, cy, tin, ph, ang = c
    e, x = card_state(t, tin)
    if e <= 0 or x <= 0:
        return
    rot = img.rotate(ang + 1.2 * math.sin(t * 1.4 + ph), resample=Image.BICUBIC, expand=True)
    rot = fade_alpha(rot, x)
    place(canvas, rot, cx, cy + 12 * math.sin(t * 2.2 + ph), e=e, rise=60, scale0=0.86, size_ref=70)

def seg_uiworld(n, t):
    z = lerp(1.0, 1.04, (t - 2.3) / 3.8)
    rgb, a = ham_view(n, z)
    out = rgb.convert("RGBA")
    for c in CARDS_BEHIND:
        draw_card(out, c, t)
    out.paste(rgb, (0, 0), a)
    for c in CARDS_FRONT:
        draw_card(out, c, t)
    T.draw_block(out, (2.3, 4.12, [(64, "soft", [("ama", 2.28), ("ben", 2.54), ("senden", 2.9), ("dostane", 3.34), ("olarak", 3.86)])]), t, 540, 1210)
    T.draw_block(out, (4.12, 9, [(66, None, [("uygulamayı", 4.12), ("görmeden", 4.7), ("karar", 5.1)]),
                                 (94, "grad", [("vermeni", 5.46), ("istemiyorum.", 5.84)])]), t, 540, 1210)
    return out

PH_W, PH_CY = 480, 660   # phone resting size / position in the app section
ROWS = [(9.58, "Sinyalleri incele"), (10.54, "Grafik analizlerini gör"), (11.76, "QR AI'ya sorular sor")]

def screen_content(n, t):
    def rel(start):
        return max(0, n - round(start * FPS))
    if t < 9.4:
        return rec_home.get(rel(6.02))
    if t < 10.5:
        img = rec_score.get(rel(9.4))
        zz = 1 + 0.85 * smooth((t - 9.62) / 0.55)  # digital zoom on the 95 gauge
        fx, fy = 0.5, 0.42
        cw, ch = SW / zz, SH / zz
        l, tp = clamp(fx * SW - cw / 2, 0, SW - cw), clamp(fy * SH - ch / 2, 0, SH - ch)
        img = img.crop((int(l), int(tp), int(l + cw), int(tp + ch))).resize((SW, SH), Image.BILINEAR)
        if t > 10.38:
            img = Image.blend(img, chart_screen(0), smooth((t - 10.38) / 0.12))
        return img
    if t < 11.7:
        img = chart_screen((t - 10.5) / 0.95)
        if t > 11.58:
            img = Image.blend(img, rec_qr.get(rel(11.58)), smooth((t - 11.58) / 0.12))
        return img
    return rec_qr.get(rel(11.58))

def check_icon(e_ring, e_tick, size=72):
    img = Image.new("RGBA", (size + 8, size + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = size / 2 + 4
    r = size / 2
    d.ellipse((c - r, c - r, c + r, c + r), outline=(255, 255, 255, int(120 * e_ring)), width=4)
    if e_tick > 0:
        rr = r * lerp(0.6, 1.0, ease(e_tick * 1.6))
        fill = T.gradient_fill(int(2 * rr) + 1, int(2 * rr) + 1, 0, 2 * rr).convert("RGBA")
        fill.putalpha(Image.new("L", fill.size, 0))
        m = Image.new("L", fill.size, 0)
        ImageDraw.Draw(m).ellipse((0, 0, fill.width - 1, fill.height - 1), fill=int(255 * clamp(e_tick * 2)))
        fill.putalpha(m)
        img.alpha_composite(fill, (int(c - rr), int(c - rr)))
        pts = [(c - r * 0.42, c + r * 0.02), (c - r * 0.1, c + r * 0.34), (c + r * 0.46, c - r * 0.32)]
        seg = clamp((e_tick - 0.25) / 0.75) * 2
        path = [pts[0]]
        for i in range(2):
            p = clamp(seg - i)
            if p > 0:
                path.append((lerp(pts[i][0], pts[i + 1][0], p), lerp(pts[i][1], pts[i + 1][1], p)))
        if len(path) > 1:
            d.line(path, fill=(255, 255, 255, 255), width=7, joint="curve")
    return img

def draw_checklist(out, t, a=1.0):
    e = ease((t - 9.4) / 0.4) * a
    if e <= 0:
        return
    glass(out, (80, 1290, 1000, 1830), r=46, e=e)
    for i, (tin, txt) in enumerate(ROWS):
        cy = 1395 + i * 160
        er = ease((t - tin + 0.1) / 0.3)
        if er <= 0:
            continue
        icon = check_icon(er, clamp((t - tin - 0.05) / 0.45))
        place(out, fade_alpha(icon, a), 175, cy, e=er, rise=30, scale0=0.8, size_ref=40)
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        T.draw_word(lay, txt, 58, None, 245, cy - 58 * 0.68, tin, t)
        out.alpha_composite(fade_alpha(lay, a))

def seg_app(n, t):
    out = blurred_bg(n)
    # pull-back reveal: from inside the screen out to the phone
    p = smooth((t - 6.1) / 1.25)
    k = 4.2 ** (1 - p)
    # zoom-through at the end: dive into the screen
    zt = clamp((t - 13.62) / 0.42) ** 3
    k *= 1 + 7 * zt
    sw = PH_W * k
    sh = sw * SH / SW
    fx, fy = 0.5, lerp(0.24, 0.5, zt)
    X = 540
    Y = lerp(lerp(960, PH_CY + (0.24 - 0.5) * PH_W * SH / SW, p), 960, zt)
    scr = screen_content(n, t)
    sl, st = X - fx * sw, Y - fy * sh          # screen top-left on the canvas
    if sw > 1300:
        # phone far bigger than the frame: only the visible part of the screen matters
        box = (-sl / sw * SW, -st / sh * SH, (W - sl) / sw * SW, (H - st) / sh * SH)
        vis = scr.crop(tuple(int(v) for v in box)).resize((W, H), Image.BILINEAR)
        if zt > 0.05:
            vis = vis.filter(ImageFilter.GaussianBlur(zt * 6))
        out.paste(vis, (0, 0))
    else:
        ph, off = phone(scr, sw)
        if zt > 0.05:
            ph = ph.filter(ImageFilter.GaussianBlur(zt * 6))
        out.alpha_composite(ph, (int(sl - off), int(st - off)))
    # glass caption card (6.3 - 9.4) and checklist (9.4 - 13.7)
    if t < 9.45:
        ge = ease((t - 6.22) / 0.4) * (1 - smooth((t - 9.3) / 0.15))
        glass(out, (80, 1450, 1000, 1800), r=46, e=ge)
        T.draw_block(out, (6.25, 7.02, [(84, None, [("önce", 6.30), ("indir,", 6.54)])]), t, 540, 1625)
        T.draw_block(out, (7.02, 9.36, [(114, "grad", [("3", 7.04), ("gün", 7.20), ("ücretsiz", 7.40)]),
                                        (58, None, [("deneme", 8.12), ("sürümüne", 8.44), ("hemen", 8.82), ("başla.", 9.0)])]), t, 540, 1625)
    else:
        draw_checklist(out, t, a=1 - smooth((t - 13.6) / 0.2))
    return out

FRAME_BOX = (80, 520, 1000, 1760)

def seg_framebreak(n, t):
    out = BG.convert("RGBA")
    g = ImageDraw.Draw(out)
    for gx in range(0, W, 90):
        g.line((gx, 0, gx, H), fill=(255, 255, 255, 10))
    for gy in range(0, H, 90):
        g.line((0, gy, W, gy), fill=(255, 255, 255, 10))
    rgb, a_person = ham_view(n, 1.0, couch=False)
    x0, y0, x1, y1 = FRAME_BOX
    m = rounded_mask((x1 - x0, y1 - y0), 46)
    sh, pad = shadow_of(m, 30, 0.7)
    out.alpha_composite(sh, (x0 - pad, y0 - pad + 14))
    out.paste(rgb.crop(FRAME_BOX), (x0, y0), m)
    ImageDraw.Draw(out).rounded_rectangle(FRAME_BOX, 46, outline=(255, 255, 255, 110), width=3)
    out.paste(rgb, (0, 0), a_person)            # head and hands break out of the frame
    T.draw_block(out, (13.9, 99, [(62, None, [("senin", 13.96), ("için", 14.2), ("faydalı", 14.48), ("mı", 15.06), ("değil", 15.22), ("mi", 15.48)]),
                                 (100, "grad", [("ona", 15.7), ("göre", 15.9), ("karar", 16.08), ("ver.", 16.38)])]), t, 540, 1600)
    zi = 1 - ease((t - 14.0) / 0.5)              # settle after the zoom-through
    if zi > 0:
        s = 1 + 0.18 * zi
        cw, ch = W / s, H / s
        out = out.crop((int((W - cw) / 2), int((H - ch) / 2), int((W + cw) / 2), int((H + ch) / 2))).resize((W, H), Image.BILINEAR)
    return out

def seg_couchwall(n, t):
    bg = BG.convert("RGBA")
    y = -200 - (t - 16.45) * 34
    bg.alpha_composite(SWALL, (int((W - SWALL.width) / 2), int(y)))
    vg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    vgd = ImageDraw.Draw(vg)
    for i in range(40):
        vgd.rectangle((0, i * 8, W, i * 8 + 8), fill=(6, 10, 24, int(200 * (1 - i / 40))))
    bg.alpha_composite(vg)
    out = over_person(bg, n, lerp(1.02, 1.06, (t - 16.45) / 3.15))
    T.draw_block(out, (16.4, 99, [(62, None, [("quantradar", 16.54), ("ai", 17.08), ("ile", 17.3), ("güzel", 17.56), ("işler", 17.96)]),
                                 (100, "grad", [("başaracağımıza", 18.38)]),
                                 (62, None, [("inanıyorum.", 19.22)])]), t, 540, 1500)
    return out

def seg_chart(n, t):
    bg = BG.convert("RGBA")
    draw_chart(bg, (-20, 260, W + 20, 1180), ease((t - 19.62) / 1.4), line_w=9)
    out = over_person(bg, n, lerp(1.06, 1.02, (t - 19.6) / 2.1))
    T.draw_block(out, (19.6, 21.0, [(72, None, [("piyasaya", 19.86), ("seyirci", 20.2)]),
                                    (124, "grad", [("kalmayın.", 20.56)])]), t, 540, 1470)
    ge = ease((t - 20.96) / 0.35)
    if ge > 0:
        glass(out, (110, 1420, 970, 1740), r=46, e=ge)
        T.draw_block(out, (20.98, 99, [(54, "soft", [("quantradar", 21.0), ("ai", 21.0)]),
                                       (116, "grad", [("aramıza", 21.02), ("katılın.", 21.3)])], {"hold": True}), t, 540, 1580)
    return out

SEGS = [(0.0, seg_cover), (1.5, seg_wall), (2.3, seg_uiworld), (6.1, seg_app),
        (14.05, seg_framebreak), (16.45, seg_couchwall), (19.6, seg_chart)]
XF = 0.08  # half crossfade between segments

def frame(n):
    t = n / FPS
    idx = max(i for i, (s, _) in enumerate(SEGS) if t >= s)
    cur = SEGS[idx][1](n, t)
    # blend with neighbour around boundaries
    if idx + 1 < len(SEGS) and t > SEGS[idx + 1][0] - XF:
        nxt = SEGS[idx + 1][1](n, t)
        cur = Image.blend(cur, nxt, smooth((t - (SEGS[idx + 1][0] - XF)) / (2 * XF)))
    elif idx > 0 and t < SEGS[idx][0] + XF:
        prv = SEGS[idx - 1][1](n, t)
        cur = Image.blend(prv, cur, smooth((t - (SEGS[idx][0] - XF)) / (2 * XF)))
    cur = cur.convert("RGB")
    if t < 0.32:  # opening defocus reveal
        cur = Image.blend(cur.filter(ImageFilter.GaussianBlur(26)), cur, ease(t / 0.32))
    return cur

enc = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "slow", "-crf", "22" if PREVIEW else "16",
                        "-pix_fmt", "yuv420p", OUT], stdin=subprocess.PIPE)
n0, n1 = round(T0 * FPS), min(NF, round(T1 * FPS))
for n in range(n0, n1):
    enc.stdin.write(frame(n).tobytes())
    if n % 50 == 0:
        print("frame", n, flush=True)
enc.stdin.close()
enc.wait()
print("done")
