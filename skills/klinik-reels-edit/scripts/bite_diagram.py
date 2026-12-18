"""Animated front-view bite diagrams (crossbite / open bite) for a glass card."""
from PIL import Image, ImageDraw, ImageFilter

SS = 2                       # supersampling
CW, CH = 760, 420            # diagram size (final px)
WIDTHS = [40, 46, 52, 58, 72, 72, 58, 52, 46, 40]
UP_H = [70, 80, 90, 104, 118, 118, 104, 90, 80, 70]
LO_H = [62, 70, 78, 88, 98, 98, 88, 78, 70, 62]
FRONT = range(3, 7)
GAP = 5
TOOTH = (247, 249, 255)
SHADE = (205, 214, 232)
GUM = (214, 120, 140)
GUM_D = (180, 92, 115)

def _lerp(a, b, p):
    return a + (b - a) * p

def _tooth(img, box, r, lower, front_shadow=False):
    x0, y0, x1, y1 = box
    if front_shadow:  # soft drop shadow so overlapping teeth read as in front
        sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle((x0, y0 + 4 * SS, x1, y1 + 4 * SS), r, fill=(10, 20, 45, 150))
        img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6 * SS)))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(box, r, fill=SHADE if lower else TOOTH, outline=(70, 82, 110), width=2 * SS)
    w = x1 - x0
    d.rounded_rectangle((x0 + w * 0.22, y0 + 6 * SS, x1 - w * 0.22, y1 - 6 * SS), r * 0.6,
                        fill=(236, 241, 252) if lower else (255, 255, 255))

def draw(mode, close, hl):
    """mode: 'cross' | 'open'; close 0..1 (jaw closing); hl 0..1 (highlight)."""
    W, H = CW * SS, CH * SS
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    cx = W / 2
    total = sum(WIDTHS) * SS + GAP * SS * (len(WIDTHS) - 1)
    occ = H * 0.5
    sep = _lerp(80, 0, close) * SS
    xs, x = [], cx - total / 2
    for w in WIDTHS:
        xs.append((x, x + w * SS))
        x += (w + GAP) * SS
    def curve(i):
        k = abs(i - 4.5) / 4.5
        return 12 * SS * k * k
    up, lo = occ - sep / 2, occ + sep / 2
    L, R = xs[0][0] - 26 * SS, xs[-1][1] + 26 * SS
    d.rounded_rectangle((L, up - 190 * SS, R, up - 66 * SS), 60 * SS, fill=GUM)
    d.rounded_rectangle((L, lo + 58 * SS, R, lo + 180 * SS), 60 * SS, fill=GUM)

    def upper_box(i):
        x0, x1 = xs[i]
        bottom = up + 16 * SS * close - curve(i)          # normal: upper overlaps lower
        if i in FRONT:
            if mode == "cross":
                bottom = up - curve(i)
            else:
                bottom = up - (22 * SS) * close - curve(i)
        return (x0, bottom - UP_H[i] * SS, x1, bottom)

    def lower_box(i):
        x0, x1 = xs[i]
        top = lo + curve(i)
        if i in FRONT:
            top = lo - 26 * SS * close if mode == "cross" else lo + 28 * SS * close
        return (x0, top, x1, top + LO_H[i] * SS)

    for i in range(10):
        if not (mode == "cross" and i in FRONT):
            _tooth(img, lower_box(i), 14 * SS, True)
    for i in range(10):
        _tooth(img, upper_box(i), 16 * SS, False, front_shadow=True)
    if mode == "cross":       # lower front teeth bite IN FRONT of the upper ones
        for i in FRONT:
            _tooth(img, lower_box(i), 14 * SS, True, front_shadow=True)

    if hl > 0:
        a = int(255 * hl)
        x0, x1 = xs[3][0] - 14 * SS, xs[6][1] + 14 * SS
        y0, y1 = (occ - 64 * SS, occ + 40 * SS) if mode == "cross" else (occ - 52 * SS, occ + 58 * SS)
        ring = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        rd = ImageDraw.Draw(ring)
        rd.rounded_rectangle((x0, y0, x1, y1), 30 * SS, outline=(110, 165, 255, a), width=6 * SS)
        glow = ring.filter(ImageFilter.GaussianBlur(10 * SS))
        img.alpha_composite(glow)
        img.alpha_composite(ring)
    return img.resize((CW, CH), Image.LANCZOS)
