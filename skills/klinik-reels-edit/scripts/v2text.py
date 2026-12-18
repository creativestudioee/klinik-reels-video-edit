"""Caption style v2 as a library: word-by-word build, blur->sharp + rise, gradient lines.
Block = (start, end, lines, opts); line = (size, style, [(word, t_in), ...])
style: None = white, "soft" = soft white, "grad" = blue gradient."""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FPS = 25
ENTRY = 0.24
OUT_FADE = 0.12
TRACK = -0.03
WHITE = (255, 255, 255)
SOFT = (236, 242, 255)
GRAD = ((178, 212, 255), (72, 122, 246))
FONT = None

_fonts, _sprites = {}, {}

def init(font_path):
    global FONT
    FONT = font_path

def font(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size)
    return _fonts[size]

def text_width(word, size):
    return font(size).getlength(word) + TRACK * size * (len(word) - 1)

def text_mask(word, size, pad):
    f = font(size)
    w = int(text_width(word, size)) + 2 * pad
    h = int(size * 1.35) + 2 * pad
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    for i, ch in enumerate(word):  # keep kerning, tighten tracking
        d.text((pad + f.getlength(word[:i]) + TRACK * size * i, pad), ch, font=f, fill=255)
    return mask

def gradient_fill(w, h, y0, y1, top=GRAD[0], bot=GRAD[1]):
    g = Image.new("RGB", (1, h))
    for y in range(h):
        t = min(1, max(0, (y - y0) / max(1, (y1 - y0))))
        g.putpixel((0, y), tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3)))
    return g.resize((w, h))

def sprite(word, size, style, shadow=True):
    key = (word, size, style, shadow)
    if key in _sprites:
        return _sprites[key]
    pad = int(size * 0.35)
    mask = text_mask(word, size, pad)
    w, h = mask.size
    if style == "grad":
        fill = gradient_fill(w, h, pad + size * 0.25, pad + size * 1.05)
    else:
        fill = Image.new("RGB", (w, h), SOFT if style == "soft" else WHITE)
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if shadow:  # tight contact shadow + wide soft halo
        tight = mask.filter(ImageFilter.GaussianBlur(size * 0.05)).point(lambda v: int(v * 0.55))
        wide = mask.filter(ImageFilter.GaussianBlur(size * 0.2)).point(lambda v: min(255, int(v * 0.9)))
        img.paste((0, 0, 0, 255), (0, int(size * 0.06)), wide)
        img.paste((0, 0, 0, 255), (0, int(size * 0.04)), tight)
    img.paste(fill, (0, 0), mask)
    _sprites[key] = (img, pad)
    return img, pad

def ease(p):
    return 1 - (1 - p) ** 3

def enter(img, size, e):
    """blur->sharp + fade for entry progress e (0..1, eased)."""
    if e >= 1:
        return img
    img = img.filter(ImageFilter.GaussianBlur((1 - e) * size * 0.16))
    img.putalpha(img.getchannel("A").point(lambda v: int(v * e)))
    return img

def draw_word(canvas, word, size, style, x, y, t_in, t, from_right=False):
    p = min(1.0, max(0.0, (t - t_in) / ENTRY))
    if p <= 0:
        return
    e = ease(p)
    img, pad = sprite(word, size, style)
    img = enter(img, size, e)
    dx = (1 - e) * 70 if from_right else 0
    dy = 0 if from_right else (1 - e) * size * 0.4
    canvas.alpha_composite(img, (int(x - pad + dx), int(y - pad + dy)))

def draw_block(canvas, block, t, cx, cy):
    start, end, lines = block[:3]
    if not (start <= t < end):
        return
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    space = 0.22
    overlap = 0.12 * max(s for s, _, _ in lines) if len(lines) > 1 else 0
    heights = [s * (0.95 if i == 0 else 1.0) for i, (s, _, _) in enumerate(lines)]
    y = cy - (sum(heights) - overlap) / 2
    for li, (size, style, words) in enumerate(lines):
        widths = [text_width(w, size) for w, _ in words]
        x = cx - (sum(widths) + space * size * (len(words) - 1)) / 2
        for wi, ((w, tin), ww) in enumerate(zip(words, widths)):
            last = len(lines) > 1 and li == len(lines) - 1 and wi == len(words) - 1
            draw_word(layer, w, size, style, x, y - size * 0.18, tin, t, from_right=last)
            x += ww + space * size
        y += heights[li] - (overlap if li == 0 else 0)
    if end - t < OUT_FADE and not (len(block) > 3 and block[3].get("hold")):
        a = max(0.0, (end - t) / OUT_FADE)
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * a)))
    canvas.alpha_composite(layer)
