"""Vural Dent — Gözlük (pre-cut HAM): QuantRadar-style effects + DJI loupe B-roll.
Usage: gozluk.py <out.mp4> [--no-music] [--preview] [--frames 10,50,...]"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter
sys.path.insert(0, os.path.expanduser("~/.claude/skills/klinik-reels-edit/scripts"))
import v2text as T

TOOLS = os.path.expanduser("~/.reels-tools")
FF = os.path.join(TOOLS, "bin", "ffmpeg")
AUD = os.path.join(TOOLS, "audio")
G = os.path.dirname(os.path.abspath(__file__))
HAM = "/Users/yasaamedia/Desktop/Elyas/VURAL/Gözlük/v.deo/Ham.mp4"
SEG = os.path.join(G, "seg")  # DJI clips: vidstab (smoothing 60) + D-Log grade
OUT = sys.argv[1]
PREVIEW = "--preview" in sys.argv
W, H, FPS = 1080, 1920, 24
BW, BH = 1296, 2304
DUR = 34.5
NF = int(round(DUR * FPS))
T.init(os.path.join(TOOLS, "fonts", "ProximaNova-Bold.otf"))
# Vural brand: dark green + white
GREEN_TOP, GREEN_BOT = (186, 244, 210), (22, 122, 78)
T.gradient_fill.__defaults__ = (GREEN_TOP, GREEN_BOT)
GLASS_COL = (6, 34, 24)
DEEP_GREEN = (12, 70, 46)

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
    def __init__(self, path, ss=0.0, slow=1.0):
        self.args = [FF, "-v", "error", "-ss", str(max(0, ss)), "-i", path, "-an", "-vf",
                     f"setpts={slow}*PTS,fps={FPS},scale={BW}:{BH},format=rgb24", "-f", "rawvideo", "-"]
        self.p, self.idx, self.cur = None, -1, None

    def get(self, i):
        if self.p is None:
            self.p = subprocess.Popen(self.args, stdout=subprocess.PIPE)
        n = BW * BH * 3
        while self.idx < i:
            buf = self.p.stdout.read(n)
            if len(buf) < n:
                break
            self.cur = Image.frombytes("RGB", (BW, BH), buf)
            self.idx += 1
        return self.cur

FY = 0.40

def crop_box(z, fx=0.5, fy=FY):
    bw = 1 / z
    return clamp(fx - bw / 2, 0, 1 - bw), clamp(fy - bw / 2, 0, 1 - bw), bw

def crop_zoom(src, z, fx=0.5, fy=FY, res=Image.LANCZOS):
    l, tp, bw = crop_box(z, fx, fy)
    return src.crop((int(l * src.width), int(tp * src.height), int((l + bw) * src.width), int((tp + bw) * src.height))).resize((W, H), res)

def to_out(nx, ny, z):
    l, tp, bw = crop_box(z)
    return (nx - l) / bw * W, (ny - tp) / bw * H

# HAM's own jump cuts -> alternate framing per piece (from, to zoom)
CUTS = [0.0, 3.208, 5.625, 9.708, 13.917, 16.208, 18.208, 21.583, 23.75, 26.083, 26.667, DUR]
ZOOMS = [(1.00, 1.06), (1.00, 1.03), (1.10, 1.13), (1.00, 1.05), (1.12, 1.14), (1.02, 1.04),
         (1.08, 1.15), (1.00, 1.03), (1.12, 1.14), (1.04, 1.05), (1.00, 1.08)]
SPK = Pipe(HAM)

def speaker(n, t):
    k = max(i for i, c in enumerate(CUTS[:-1]) if t >= c - 1e-6)
    a, b = CUTS[k], CUTS[k + 1]
    z = lerp(*ZOOMS[k], smooth((t - a) / (b - a)))
    return k, SPK.get(n), z

# ---------- B-roll (graded + stabilized DJI D-Log clips) ----------
TR = 0.32
BROLL = [  # file, source start, out start, out end, zoom from, zoom to, slide axis
    ("d0107.mp4", 0.6, 5.50, 7.05, 1.00, 1.06, "y"),    # dental lup / kanal tedavisi
    ("d0108.mp4", 2.6, 12.30, 15.30, 1.00, 1.08, "x"),  # özel bir büyütme gözlüğü, özel lensler
    ("d0110.mp4", 0.32, 15.95, 18.35, 1.00, 1.06, "y"), # belirli oranlarda büyüterek (+ magnifier)
    ("d0109.mp4", 0.5, 23.55, 26.80, 1.05, 1.00, "x"),  # daha doğru ve daha kaliteli sonuçlar
]
BPIPES = [Pipe(os.path.join(SEG, f), ss - TR, slow=1.3 if f == "d0110.mp4" else 1.0) for f, ss, *_ in BROLL]

def broll(n, t, base):
    for k, (f, ss, a, b, z0, z1, ax) in enumerate(BROLL):
        if not (a - TR <= t < b + TR):
            continue
        src = BPIPES[k].get(n - round((a - TR) * FPS))
        img = crop_zoom(src, lerp(z0, z1, smooth((t - a) / (b - a))), 0.5, 0.52)
        p_in = ease((t - (a - TR)) / TR)
        alpha = min(p_in, 1 - smooth((t - b) / TR))
        if alpha <= 0:
            continue
        off = int(90 * (1 - p_in))
        lay = Image.new("RGB", (W, H))
        lay.paste(img, (off, 0) if ax == "x" else (0, off))
        base = Image.blend(base, lay, alpha) if alpha < 1 else lay
    return base

# ---------- hook: headline wall (glass + outline rows) over the clinic, behind the masked speaker ----------
def wall_strip(word="NEDEN?", size=210, gap=90):
    f = T.font(size)
    ww = int(T.text_width(word, size)) + gap
    m = Image.new("L", (ww * 4, int(size * 1.3)), 0)
    d = ImageDraw.Draw(m)
    for i in range(4):
        d.text((i * ww, 0), word, font=f, fill=255)
    return m, ww

WALL, WALL_W = wall_strip()

def hook(n, t, src, z):
    e = ease(t / 0.5)
    clinic = crop_zoom(src, z)
    bg = Image.blend(clinic.filter(ImageFilter.GaussianBlur(6)), Image.new("RGB", (W, H), (4, 26, 16)), 0.12)
    glass_m = Image.new("L", (W, H), 0)
    line_m = Image.new("L", (W, H), 0)
    for r in range(9):
        dirn = 1 if r % 2 else -1
        x = -((r * 173 + dirn * t * 240) % WALL_W) - WALL_W * 0.5
        (glass_m if r % 2 else line_m).paste(WALL, (int(x), int(-60 + r * 236)))
    if e < 1:
        glass_m = glass_m.filter(ImageFilter.GaussianBlur((1 - e) * 20)).point(lambda v: int(v * e))
        line_m = line_m.filter(ImageFilter.GaussianBlur((1 - e) * 20)).point(lambda v: int(v * e))
    # outline rows: thin deep-green stroke
    edge = ImageChops.subtract(line_m.filter(ImageFilter.MaxFilter(7)), line_m)
    bg.paste(DEEP_GREEN, (0, 0), edge.point(lambda v: int(v * 0.5)))
    # glass rows: soft shadow, frosted fill (heavier blur + white/green tint), bright rim
    sh = glass_m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.28))
    bg.paste((0, 30, 18), (0, 12), sh)
    frost = Image.blend(clinic.filter(ImageFilter.GaussianBlur(22)), Image.new("RGB", (W, H), (226, 246, 236)), 0.45)
    bg.paste(frost, (0, 0), glass_m)
    rim = ImageChops.subtract(glass_m, glass_m.filter(ImageFilter.MinFilter(5)))
    bg.paste((255, 255, 255), (0, 0), rim.point(lambda v: int(v * 0.85)))
    m = Image.open(os.path.join(G, "mask", f"{n + 1:04d}.png")).convert("L")
    bg.paste(clinic, (0, 0), crop_zoom(m, z, res=Image.BILINEAR))
    return bg

# ---------- captions ----------
WORDS = json.load(open(os.path.join(G, "words.json")))
SKIP = "skip"
# (line1, punch line2[, source token count when display text differs])
PHRASES = [
    ("hocam işlemlerde kullandığınız gözlüğü", "neden takıyorsunuz?"),
    ("işlemler sırasında kullandığım", "dental lup."),
    (SKIP, None, 10),  # kanal tedavisi ... işlemleri gibi -> check list
    ("yüksek hassasiyet gerektiren", None),
    ("işlemlerde kullanılan", None),
    ("özel bir", "büyütme gözlüğü."),
    ("üzerindeki", "özel lensler"),
    ("sayesinde dişleri", None),
    ("belirli oranlarda", "büyüterek,"),
    ("gözle görülmesi zor olan", None),
    ("detayları", "daha net"),
    ("göstererek", None),
    ("yüksek hassasiyet", "gerektiren işlemlerde"),
    ("daha doğru ve", "daha kaliteli sonuçlar"),
    ("çıkmasını sağlıyor.", None),
    ("siz de dişlerinizin", None),
    ("ihtiyaçlarını detaylı bir şekilde", None),
    ("öğrenmek için", None),
    (SKIP, None, 5),  # Vural Diş Kliniği'nde -> CTA header (BRAND)
    ("kişiye özel", "tedavi planlaması için"),
    ("bizimle", "iletişime geçebilirsiniz."),
]

def build_blocks():
    blocks, i = [], 0
    for ph in PHRASES:
        l1, l2 = ph[0], ph[1]
        toks1 = [] if l1 == SKIP else l1.split()
        toks2 = l2.split() if l2 else []
        n = ph[2] if len(ph) > 2 else len(toks1) + len(toks2)
        ws = WORDS[i:i + n]
        i += n
        d = len(toks1) + len(toks2)
        tins = [ws[min(n - 1, int(j * n / d))]["s"] for j in range(d)]
        lines = []
        hk = not blocks
        if toks1:
            lines.append([86 if hk else (70 if toks2 else 74), None, list(zip(toks1, tins[:len(toks1)]))])
        if toks2:
            lines.append([124 if hk else 118, "grad", list(zip(toks2, tins[len(toks1):]))])
        for ln in lines:
            while sum(T.text_width(w, ln[0]) for w, _ in ln[2]) + 0.22 * ln[0] * (len(ln[2]) - 1) > 840:
                ln[0] -= 4
        blocks.append([ws[0]["s"] - 0.04, None, [tuple(l) for l in lines], l1 == SKIP])
    assert i == len(WORDS), (i, len(WORDS))
    for k, b in enumerate(blocks):
        b[1] = blocks[k + 1][0] if k + 1 < len(blocks) else DUR + 1
    return [(b[0], b[1], b[2]) for b in blocks if not b[3]]

BLOCKS = build_blocks()
PUNCH_T = [b[0] for b in BLOCKS if len(b[2]) > 1]
CTA_T = 29.70
GLASS_T = (21.50, 23.62)
# brand header stays in the CTA panel until the end; words on "Ural / Diş / Klinik"
BRAND = (29.78, DUR + 1, [(92, None, [("vural", 29.82), ("diş", 30.16), ("kliniği'nde", 30.38)])], {"hold": True})
CTA_Y = 1545

def glass(canvas, box, r=46, e=1.0, tint=0.5, col=GLASS_COL):
    if e <= 0:
        return
    x0, y0, x1, y1 = box
    dy = int((1 - e) * 40)
    y0, y1 = y0 + dy, y1 + dy
    size = (x1 - x0, y1 - y0)
    region = canvas.crop((x0, y0, x1, y1)).convert("RGB").filter(ImageFilter.GaussianBlur(26))
    region = Image.blend(region, Image.new("RGB", size, col), tint)
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=255)
    sh = Image.new("RGBA", (size[0] + 120, size[1] + 120), (0, 0, 0, 0))
    sm = Image.new("L", sh.size, 0)
    ImageDraw.Draw(sm).rounded_rectangle((60, 60, 60 + size[0], 60 + size[1]), r, fill=int(110 * e))
    sh.putalpha(sm.filter(ImageFilter.GaussianBlur(24)))
    canvas.alpha_composite(sh, (x0 - 60, y0 - 50))
    panel = region.convert("RGBA")
    panel.putalpha(m.point(lambda v: int(v * e)))
    ImageDraw.Draw(panel).rounded_rectangle((1, 1, size[0] - 2, size[1] - 2), r, outline=(255, 255, 255, int(85 * e)), width=2)
    canvas.alpha_composite(panel, (x0, y0))

# ---------- check list (replaces captions for the treatments) ----------
ROWS = [(5.54, "kanal tedavisi"), (7.00, "diş dolgusu"), (7.86, "estetik diş hekimliği")]
CL_IN, CL_OUT = 5.52, 9.62

def fade_alpha(img, a):
    if a >= 1:
        return img
    img = img.copy()
    img.putalpha(img.getchannel("A").point(lambda v: int(v * a)))
    return img

def check_icon(e_ring, e_tick, size=72):
    img = Image.new("RGBA", (size + 8, size + 8), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c, r = size / 2 + 4, size / 2
    d.ellipse((c - r, c - r, c + r, c + r), outline=(255, 255, 255, int(120 * e_ring)), width=4)
    if e_tick > 0:
        rr = r * lerp(0.6, 1.0, ease(e_tick * 1.6))
        fill = T.gradient_fill(int(2 * rr) + 1, int(2 * rr) + 1, 0, 2 * rr).convert("RGBA")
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

def checklist(out, t):
    a = 1 - smooth((t - CL_OUT) / 0.25)
    e = ease((t - CL_IN) / 0.4) * a
    if e <= 0:
        return
    glass(out, (90, 1290, 990, 1730), e=e)
    for i, (tin, txt) in enumerate(ROWS):
        cy = 1385 + i * 150
        er = ease((t - tin + 0.1) / 0.3)
        if er <= 0:
            continue
        icon = check_icon(er, clamp((t - tin - 0.05) / 0.45))
        icon = T.enter(icon, 40, er) if er < 1 else icon
        out.alpha_composite(fade_alpha(icon, a), (175 - icon.width // 2, int(cy - icon.height / 2 + (1 - er) * 30)))
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        T.draw_word(lay, txt, 58, None, 245, cy - 58 * 0.68, tin, t)
        out.alpha_composite(fade_alpha(lay, a))

# ---------- magnifier loupe ----------
def magnifier(img, t, a, b, cx, cy, r, zoom, label):
    e = ease((t - a) / 0.4) * (1 - smooth((t - b + 0.05) / 0.25))
    if e <= 0:
        return img
    cx, cy = int(cx), int(cy)
    rr = max(4, int(r * lerp(0.6, 1.0, e)))
    z = lerp(1.0, zoom, e)
    half = rr / z
    patch = img.crop((int(cx - half), int(cy - half), int(cx + half), int(cy + half))).resize((2 * rr, 2 * rr), Image.LANCZOS)
    m = Image.new("L", (2 * rr, 2 * rr), 0)
    ImageDraw.Draw(m).ellipse((0, 0, 2 * rr - 1, 2 * rr - 1), fill=int(255 * e))
    out = img.convert("RGBA")
    sh = Image.new("RGBA", (2 * rr + 120, 2 * rr + 120), (0, 0, 0, 0))
    sm = Image.new("L", sh.size, 0)
    ImageDraw.Draw(sm).ellipse((60, 60, 60 + 2 * rr, 60 + 2 * rr), fill=int(150 * e))
    sh.putalpha(sm.filter(ImageFilter.GaussianBlur(26)))
    out.alpha_composite(sh, (cx - rr - 60, cy - rr - 44))
    pc = patch.convert("RGBA")
    pc.putalpha(m)
    out.alpha_composite(pc, (cx - rr, cy - rr))
    ring = Image.new("RGBA", (2 * rr + 20, 2 * rr + 20), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse((6, 6, 2 * rr + 13, 2 * rr + 13), outline=(255, 255, 255, int(220 * e)), width=7)
    out.alpha_composite(ring, (cx - rr - 10, cy - rr - 10))
    if label:
        lab = T.sprite(f"{lerp(1.0, 3.5, ease((t - a) / 0.9)):.1f}x", 64, "grad")[0]
        out.alpha_composite(T.enter(lab.copy(), 64, e), (int(cx - rr - lab.width * 0.45), int(cy - rr - 50)))
    return out.convert("RGB")

def frame(n):
    t = n / FPS
    k, src, z = speaker(n, t)
    if k == 0:
        img = hook(n, t, src, z)
    else:
        img = crop_zoom(src, z)
        if 18.208 <= t < 21.583:  # "zor olan detayları" soft -> "daha net" sharp
            bl = smooth((t - 19.6) / 0.5) * (1 - smooth((t - 20.62) / 0.25)) * 4.5
            if bl > 0.3:
                img = img.filter(ImageFilter.GaussianBlur(bl))
    if 4.7 <= t < 5.7:  # she holds the loupe up: "dental lup"
        cx, cy = to_out(0.515, 0.595, z)
        img = magnifier(img, t, 4.82, 5.62, cx, cy, 190, 2.0, False)
    img = broll(n, t, img)
    img = magnifier(img, t, 16.55, 18.25, lerp(790, 845, smooth((t - 16.55) / 1.2)), 1160, 215, 2.4, True)
    out = img.convert("RGBA")
    checklist(out, t)
    if GLASS_T[0] - 0.1 <= t < GLASS_T[1] + 0.25:
        glass(out, (80, 1335, 1000, 1630), e=ease((t - GLASS_T[0] + 0.1) / 0.35) * (1 - smooth((t - GLASS_T[1]) / 0.2)))
    if t >= CTA_T - 0.1:
        glass(out, (70, 1230, 1010, 1720), e=ease((t - CTA_T + 0.1) / 0.4) * (1 - smooth((t - 33.95) / 0.4)))
        T.draw_block(out, BRAND, t, 540, 1335)
    for b in BLOCKS:
        T.draw_block(out, b, t, 540, CTA_Y if b[0] > CTA_T else 1480)
    out = out.convert("RGB")
    if t > 33.95:  # follow the HAM fade to black
        out = Image.blend(out, Image.new("RGB", (W, H)), smooth((t - 33.95) / 0.5))
    if t < 0.3:
        out = Image.blend(out.filter(ImageFilter.GaussianBlur(24)), out, ease(t / 0.3))
    return out

if "--frames" in sys.argv:
    want = sorted(int(x) for x in sys.argv[sys.argv.index("--frames") + 1].split(","))
    for n in range(max(want) + 1):
        f = frame(n)
        if n in want:
            f.resize((360, 640)).save(f"{OUT}_{n:04d}.jpg")
    sys.exit()

vid = OUT + ".video.mp4"
enc = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "slow", "-crf", "22" if PREVIEW else "16",
                        "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
for n in range(NF):
    enc.stdin.write(frame(n).tobytes())
enc.stdin.close()
enc.wait()

# ---------- audio: voice + soft SFX + music ----------
args = [FF, "-y", "-v", "error", "-i", vid, "-i", HAM]
fc = [f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,"
      f"acompressor=threshold=-20dB:ratio=2.5:attack=5:release=90,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[voice]"]
SFX = [("thin_swoosh.mp3", 0.2, 0.22), ("simple_whoosh.mp3", 3.15, 0.2), ("sparkle.mp3", 4.85, 0.15), ("sparkle.mp3", 16.6, 0.15)] + \
      [("simple_whoosh.mp3", b[2] - TR - 0.05, 0.22) for b in BROLL] + \
      [("soft_pop.mp3", r[0], 0.5) for r in ROWS] + \
      [("soft_pop.mp3", p, 0.45) for p in PUNCH_T[1:] if not CL_IN <= p <= CL_OUT] + [("sparkle.mp3", CTA_T, 0.18)]
mix = ["[voice]"]
for k, (f, t0, v) in enumerate(SFX):
    args += ["-i", os.path.join(AUD, f)]
    ms = int(max(0, t0) * 1000)
    fc.append(f"[{k + 2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{k}]")
    mix.append(f"[s{k}]")
if "--no-music" not in sys.argv:
    args += ["-ss", "14.0", "-i", os.path.join(AUD, "music_house.mp3")]
    fc.append(f"[{len(SFX) + 2}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{DUR:.2f},"
              f"volume=0.12,afade=t=in:d=0.3,afade=t=out:st={DUR - 0.8:.2f}:d=0.8[mus]")
    mix.append("[mus]")
fc.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.95[aout]")
args += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.2f}", OUT]
subprocess.run(args, check=True)
os.remove(vid)
print("done", DUR)
