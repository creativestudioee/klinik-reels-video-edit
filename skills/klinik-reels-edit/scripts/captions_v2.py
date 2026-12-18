"""Caption style v2: word-by-word build, blur->sharp + rise, 2-line punch blocks
(small white line over big blue-gradient line). Renders RGBA PNG sequences.
Usage: captions_v2.py <font.otf> <front_dir> <behind_dir>"""
import os, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT, FRONT_DIR, BEHIND_DIR = sys.argv[1:4]
FPS, DUR = 25, 17.84
NF = round(DUR * FPS)
ENTRY = 0.24          # seconds per word entry
OUT_FADE = 0.12       # soft disappear
TRACK = -0.03         # tracking as fraction of font size
WHITE = (255, 255, 255)
SOFT = (236, 242, 255)
GRAD = ((178, 212, 255), (72, 122, 246))  # top -> bottom

_fonts = {}
def font(size):
    if size not in _fonts:
        _fonts[size] = ImageFont.truetype(FONT, size)
    return _fonts[size]

def text_width(word, size):
    return font(size).getlength(word) + TRACK * size * (len(word) - 1)

_sprites = {}
def sprite(word, size, grad):
    """Sharp RGBA sprite of a word with soft shadow; returns (img, pad)."""
    key = (word, size, grad)
    if key in _sprites:
        return _sprites[key]
    f = font(size)
    pad = int(size * 0.35)
    w = int(text_width(word, size)) + 2 * pad
    h = int(size * 1.35) + 2 * pad
    mask = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(mask)
    for i, ch in enumerate(word):  # keep kerning, tighten tracking
        x = pad + f.getlength(word[:i]) + TRACK * size * i
        d.text((x, pad), ch, font=f, fill=255)
    if grad:
        top, bot = GRAD
        g = Image.new("RGB", (1, h))
        y0, y1 = pad + size * 0.25, pad + size * 1.05
        for y in range(h):
            t = min(1, max(0, (y - y0) / (y1 - y0)))
            g.putpixel((0, y), tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3)))
        fill = g.resize((w, h))
    else:
        fill = Image.new("RGB", (w, h), grad is None and WHITE or SOFT)
    # light drop shadow: tight contact shadow + wide soft halo for busy backgrounds
    tight = mask.filter(ImageFilter.GaussianBlur(size * 0.05)).point(lambda v: int(v * 0.55))
    wide = mask.filter(ImageFilter.GaussianBlur(size * 0.2)).point(lambda v: min(255, int(v * 0.9)))
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    img.paste((0, 0, 0, 255), (0, int(size * 0.06)), wide)
    img.paste((0, 0, 0, 255), (0, int(size * 0.04)), tight)
    img.paste(fill, (0, 0), mask)
    _sprites[key] = (img, pad)
    return img, pad

def ease(p):
    return 1 - (1 - p) ** 3

def draw_word(canvas, word, size, grad, x, y, t_in, t, from_right=False, scale=1.0):
    p = min(1.0, max(0.0, (t - t_in) / ENTRY))
    if p <= 0:
        return
    e = ease(p)
    img, pad = sprite(word, size, grad)
    if e < 1:
        blur = (1 - e) * size * 0.16
        img = img.filter(ImageFilter.GaussianBlur(blur))
        a = img.getchannel("A").point(lambda v: int(v * e))
        img.putalpha(a)
    dx = (1 - e) * 70 * scale if from_right else 0
    dy = 0 if from_right else (1 - e) * size * 0.4
    canvas.alpha_composite(img, (int(x - pad + dx), int(y - pad + dy)))

# ---- blocks: (start, end, lines, layer). line = (size, grad, [(word, t_in), ...]) ----
def W(*pairs):
    return list(pairs)

L1, L2, SMALL, HOOK_SMALL = 72, 124, 70, 86
FRONT = [
    (0.00, 1.06, [(HOOK_SMALL, None, W(("ich", 0.0), ("habe", 0.38), ("mich", 0.56), ("hier", 0.80)))]),
    (2.00, 2.75, [(HOOK_SMALL, None, W(("gefühlt.", 2.0)))]),
    (3.02, 4.28, [(SMALL, False, W(("ich", 3.02), ("habe", 3.08), ("mich", 3.24), ("immer", 3.40), ("stets…", 3.68)))]),
    (4.28, 5.86, [(L1, None, W(("es", 4.28), ("ist", 4.44), ("eher", 4.58))),
                  (L2, True, W(("eine", 4.78), ("familie.", 5.00)))]),
    (5.88, 7.20, [(SMALL, False, W(("so", 5.88), ("wird", 5.98), ("man", 6.20), ("hier", 6.34), ("aufgenommen", 6.54)))]),
    (7.20, 9.18, [(L1, None, W(("und", 7.20), ("ich", 7.64), ("habe", 7.86), ("mich", 8.00), ("immer", 8.16))),
                  (L2, True, W(("wohl", 8.40), ("gefühlt,", 8.64)))]),
    (9.18, 10.10, [(SMALL, False, W(("egal", 9.18), ("was", 9.38), ("war.", 9.64)))]),
    (10.16, 12.56, [(L1, None, W(("ich", 10.16), ("bin", 10.32), ("mit", 10.48), ("dem", 10.66), ("ergebnis", 10.80))),
                    (L2, True, W(("super", 11.22), ("zufrieden.", 11.90)))]),
    (12.56, 14.36, [(SMALL, False, W(("und", 12.56), ("kann", 12.76), ("das", 13.10), ("alles", 13.68), ("hier", 14.02)))]),
    (14.36, DUR, [(L1, None, W(("von", 14.36), ("vorne", 14.88), ("bis", 15.32), ("zum", 16.16), ("schluss", 16.42))),
                  (L2, True, W(("nur", 16.76), ("empfehlen.", 17.16)))]),
]
# hook title BEHIND the masked speaker, drawn on the 2160x3840 composite
BEHIND = [(1.06, 2.80, [(104, None, W(("wie", 1.06), ("zu", 1.44))),
                        (215, True, W(("hause.", 1.72)))])]

def render_block(canvas, block, t, cx, cy, scale):
    start, end, lines = block
    space = 0.22
    # vertical stack: line 2 overlaps line 1 slightly (tight leading)
    heights = [s * (0.95 if i == 0 else 1.0) for i, (s, _, _) in enumerate(lines)]
    total = sum(heights) - (0.12 * lines[-1][0] if len(lines) > 1 else 0)
    y = cy - total / 2
    for li, (size, grad, words) in enumerate(lines):
        size = int(size * scale)
        widths = [text_width(w, size) for w, _ in words]
        lw = sum(widths) + space * size * (len(words) - 1)
        x = cx - lw / 2
        for wi, ((w, tin), ww) in enumerate(zip(words, widths)):
            last = li == len(lines) - 1 and wi == len(words) - 1 and len(lines) > 1
            draw_word(canvas, w, size, grad, x, y - size * 0.18, tin, t, from_right=last, scale=scale)
            x += ww + space * size
        y += heights[li] - (0.12 * lines[-1][0] if li == 0 and len(lines) > 1 else 0)
    # soft disappear
    if end - t < OUT_FADE and end < DUR - 0.01:
        a = max(0.0, (end - t) / OUT_FADE)
        canvas.putalpha(canvas.getchannel("A").point(lambda v: int(v * a)))

def render(blocks, out_dir, size, cx, cy, scale, nframes=NF):
    os.makedirs(out_dir, exist_ok=True)
    for n in range(nframes):
        t = n / FPS
        canvas = Image.new("RGBA", size, (0, 0, 0, 0))
        for b in blocks:
            if b[0] <= t < b[1]:
                layer = Image.new("RGBA", size, (0, 0, 0, 0))
                render_block(layer, b, t, cx, cy, scale)
                canvas.alpha_composite(layer)
        canvas.save(os.path.join(out_dir, f"{n + 1:04d}.png"), compress_level=1)

render(FRONT, FRONT_DIR, (1080, 1920), 540, 1390, 1.0)
render(BEHIND, BEHIND_DIR, (2160, 3840), 1080, 800, 2.0, nframes=round(2.9 * FPS))
print("ok", NF)
