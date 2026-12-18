"""Vural Dent — dental loupe video: tight-cut speaker segments, B-roll, masked hook, v2 captions.
Usage: vural.py <out.mp4> [--no-music] [--preview]"""
import json, os, subprocess, sys
from PIL import Image, ImageChops, ImageDraw, ImageFilter
sys.path.insert(0, os.path.expanduser("~/.claude/skills/klinik-reels-edit/scripts"))
import v2text as T

TOOLS = os.path.expanduser("~/.reels-tools")
FF = os.path.join(TOOLS, "bin", "ffmpeg")
AUD = os.path.join(TOOLS, "audio")
V = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "vural")
SEG = os.path.join(V, "seg")
OUT = sys.argv[1]
PREVIEW = "--preview" in sys.argv
W, H, FPS = 1080, 1920, 25
BW, BH = 1296, 2304
T.init(os.path.join(TOOLS, "fonts", "ProximaNova-Bold.otf"))

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease(p):
    return 1 - (1 - clamp(p)) ** 3

def smooth(p):
    p = clamp(p)
    return p * p * (3 - 2 * p)

def lerp(a, b, p):
    return a + (b - a) * p

# speaker takes (source in/out) — silences and retakes removed
TAKES = [(0.0, 2.25), (92.04, 94.52), (95.06, 103.45), (180.22, 194.28), (194.46, 195.10), (298.18, 306.0)]
STARTS, t = [], 0.0
for a, b in TAKES:
    STARTS.append(t)
    t += b - a
DUR = t
NF = int(round(DUR * FPS))

def out_t(src):
    for (a, b), o in zip(TAKES, STARTS):
        if a - 0.01 <= src <= b + 0.01:
            return o + src - a
    raise ValueError(src)

# per-take zoom (from, to) and focus y — alternating framing hides the jump cuts
ZOOMS = [(1.00, 1.08), (1.12, 1.15), (1.00, 1.04), (1.10, 1.15), (1.00, 1.01), (1.00, 1.07)]
FY = 0.36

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

SPK = [Pipe(os.path.join(SEG, f"s{i}.mov")) for i in range(len(TAKES))]

def crop_zoom(src, z, fx=0.5, fy=FY, size=(W, H), res=Image.LANCZOS):
    bw = 1 / z
    l = clamp(fx - bw / 2, 0, 1 - bw)
    tp = clamp(fy - bw / 2, 0, 1 - bw)
    return src.crop((int(l * src.width), int(tp * src.height), int((l + bw) * src.width), int((tp + bw) * src.height))).resize(size, res)

def speaker(n, t):
    k = max(i for i, s in enumerate(STARTS) if t >= s - 1e-6)
    lt = t - STARTS[k]
    d = TAKES[k][1] - TAKES[k][0]
    z0, z1 = ZOOMS[k]
    z = lerp(z0, z1, smooth(lt / d))
    return k, crop_zoom(SPK[k].get(n - round(STARTS[k] * FPS)), z), z

# B-roll: (file, source start, out start, out end, zoom from, zoom to, focus x, focus y, slide axis)
BROLL = [
    ("d0107.mp4", 0.6, out_t(93.55), out_t(96.10), 1.00, 1.06, 0.5, 0.52, "y"),  # dental lup
    ("g1.mp4", 1.6, out_t(101.90), out_t(180.80), 1.04, 1.00, 0.5, 0.50, "x"),   # büyütme gözlüğü
    ("d0108.mp4", 3.6, out_t(180.80), out_t(182.40), 1.00, 1.08, 0.5, 0.52, "y"), # özel lensler
    ("d0110.mp4", 0.0, out_t(182.40), out_t(184.70), 1.00, 1.06, 0.5, 0.55, "y"),  # büyüterek (+ magnifier)
    ("d0109.mp4", 0.5, out_t(191.20), out_t(193.45), 1.05, 1.00, 0.5, 0.52, "x"), # daha kaliteli sonuçlar
]
TR = 0.32
BPIPES = [Pipe(os.path.join(SEG, f), ss - TR, slow=1.3 if f == "d0110.mp4" else 1.0) for f, ss, *_ in BROLL]

def broll(n, t, base):
    for k, (f, ss, a, b, z0, z1, fx, fy, ax) in enumerate(BROLL):
        if not (a - TR <= t < b + TR):
            continue
        src = BPIPES[k].get(n - round((a - TR) * FPS))
        z = lerp(z0, z1, smooth((t - a) / (b - a)))
        img = crop_zoom(src, z, fx, fy)
        p_in = ease((t - (a - TR)) / TR)
        p_out = 1 - smooth((t - b) / TR)
        alpha = min(p_in, p_out)
        if alpha <= 0:
            continue
        dx = dy = 0
        if ax and p_in < 1:
            off = int(90 * (1 - p_in))
            dx, dy = (off, 0) if ax == "x" else (0, off)
        lay = Image.new("RGB", (W, H))
        lay.paste(img, (dx, dy))
        base = Image.blend(base, lay, alpha) if alpha < 1 else lay
    return base

# ---------- hook: title behind the masked speaker ----------
MASK_DIR = os.path.join(V, "mask")

def hook_mask(n, z):
    m = Image.open(os.path.join(MASK_DIR, f"{n + 1:04d}.png")).convert("L")
    return crop_zoom(m.resize((BW, BH)), z, res=Image.BILINEAR)

BEHIND = (0.25, 2.25, [(104, None, [("dental", 0.30)]), (230, "grad", [("lup.", 0.55)])], {"hold": True})

# ---------- captions ----------
def tr_lower(s):
    return s.replace("İ", "i").replace("I", "ı").lower()

WORDS = json.load(open(os.path.join(V, "words.json")))
def take_of(w):  # whisper starts words early; match by overlap
    return next(((a, b) for a, b in TAKES if w["e"] > a + 0.05 and w["s"] < b - 0.02), None)
SRCW = [w for w in WORDS if take_of(w)]
# (line1, punch line2) — token counts match the transcript 1:1; display text corrects it
PHRASES = [
    ("işlemlerde kullandığınız gözlüğü", "neden takıyorsunuz?"),
    ("işlemler sırasında kullandığım", "dental lup."),
    ("kanal tedavisi,", None),
    ("diş dolgusu ve", None),
    ("estetik diş hekimliği", None),
    ("işlemleri gibi", None),
    ("yüksek hassasiyet gerektiren", None),
    ("işlemlerde kullanılan", None),
    ("özel bir", "büyütme gözlüğü."),
    ("üzerindeki", "özel lensler"),
    ("sayesinde dişleri", None),
    ("belirli oranlarda", "büyüterek"),
    ("gözle görülmesi zor olan", None),
    ("detayları daha net göstererek", None),
    ("yüksek hassasiyet gerektiren", None),
    ("işlemlerde", None),
    ("daha doğru ve", "daha kaliteli sonuçlar"),
    ("çıkmasını sağlıyor.", None),
    ("siz de dişlerinizin", None),
    ("ihtiyaçlarını detaylı bir şekilde", None),
    ("öğrenmek için", None),
    ("", "vural diş kliniği'nde"),
    ("kişiye özel tedavi planlaması için", None),
    ("bizimle", "iletişime geçebilirsiniz."),
]

def build_blocks():
    blocks, i = [], 0
    for l1, l2 in PHRASES:
        toks1, toks2 = l1.split(), (l2.split() if l2 else [])
        n = len(toks1) + len(toks2)
        ws = SRCW[i:i + n]
        i += n
        tins = [out_t(clamp(w["s"], *take_of(w))) for w in ws]
        lines = []
        if toks1:
            size = 70 if toks2 else 74
            lines.append([size, None, list(zip(toks1, tins[:len(toks1)]))])
        if toks2:
            lines.append([118, "grad", list(zip(toks2, tins[len(toks1):]))])
        for ln in lines:  # auto-shrink wide lines
            while sum(T.text_width(w, ln[0]) for w, _ in ln[2]) + 0.22 * ln[0] * (len(ln[2]) - 1) > 940:
                ln[0] -= 4
        blocks.append([tins[0] - 0.04, None, [tuple(l) for l in lines], n])
    for k, b in enumerate(blocks):
        b[1] = blocks[k + 1][0] if k + 1 < len(blocks) else DUR + 1
    assert i == len(SRCW), (i, len(SRCW), [w["w"] for w in SRCW[i:]])
    return [(b[0], b[1], b[2]) for b in blocks]

BLOCKS = build_blocks()
PUNCH_T = [b[0] for b in BLOCKS if len(b[2]) > 1]
CTA_T = BLOCKS[21][0]

def glass(canvas, box, r=46, e=1.0, tint=0.5, col=(14, 22, 46)):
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
    panel = region.convert("RGBA")
    panel.putalpha(m.point(lambda v: int(v * e)))
    ImageDraw.Draw(panel).rounded_rectangle((1, 1, size[0] - 2, size[1] - 2), r, outline=(255, 255, 255, int(80 * e)), width=2)
    canvas.alpha_composite(panel, (x0, y0))

MAG_A, MAG_B = out_t(183.0), out_t(184.70)   # magnifier over the lit lens while "büyüterek"

def magnifier(img, t, r=215, zoom=2.4):
    e = ease((t - MAG_A) / 0.45) * (1 - smooth((t - MAG_B + 0.05) / 0.25))
    if e <= 0:
        return img
    cx = int(lerp(790, 845, smooth((t - MAG_A) / 1.2)))   # follows the lit lens as the camera drifts
    cy = 1160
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
    pc = patch.convert("RGBA"); pc.putalpha(m)
    out.alpha_composite(pc, (cx - rr, cy - rr))
    ring = Image.new("RGBA", (2 * rr + 20, 2 * rr + 20), (0, 0, 0, 0))
    ImageDraw.Draw(ring).ellipse((6, 6, 2 * rr + 13, 2 * rr + 13), outline=(255, 255, 255, int(220 * e)), width=7)
    out.alpha_composite(ring, (cx - rr - 10, cy - rr - 10))
    lab = T.sprite(f"{lerp(1.0, 3.5, ease((t - MAG_A) / 0.9)):.1f}x", 64, "grad")[0]
    out.alpha_composite(T.enter(lab.copy(), 64, e), (int(cx - rr - lab.width * 0.45), int(cy - rr - 50)))
    return out.convert("RGB")

def frame(n):
    t = n / FPS
    k, img, z = speaker(n, t)
    if k == 0:  # hook: title between background and speaker
        bg = img.convert("RGBA")
        T.draw_block(bg, BEHIND, t, 540, 300)
        bg = bg.convert("RGB")
        bg.paste(img, (0, 0), hook_mask(n, z))
        img = bg
    img = broll(n, t, img)
    img = magnifier(img, t)
    out = img.convert("RGBA")
    if t >= CTA_T - 0.1:
        glass(out, (70, 1270, 1010, 1700), e=ease((t - CTA_T + 0.1) / 0.4))
    for b in BLOCKS:
        T.draw_block(out, b, t, 540, 1480)
    out = out.convert("RGB")
    if t < 0.3:
        out = Image.blend(out.filter(ImageFilter.GaussianBlur(24)), out, ease(t / 0.3))
    return out

vid = OUT + ".video.mp4"
enc = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "slow", "-crf", "22" if PREVIEW else "16",
                        "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
for n in range(NF):
    enc.stdin.write(frame(n).tobytes())
enc.stdin.close()
enc.wait()

# ---------- audio: concatenated takes with 15 ms fades + SFX + music ----------
args = [FF, "-y", "-v", "error", "-i", vid]
fc, cat = [], ""
for i, (a, b) in enumerate(TAKES):
    args += ["-i", os.path.join(SEG, f"s{i}.mov")]
    d = b - a
    fc.append(f"[{i + 1}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{d:.3f},"
              f"afade=t=in:d=0.015,afade=t=out:st={d - 0.015:.3f}:d=0.015[v{i}]")
    cat += f"[v{i}]"
fc.append(f"{cat}concat=n={len(TAKES)}:v=0:a=1,highpass=f=80,acompressor=threshold=-20dB:ratio=2.5:attack=5:release=90,"
          f"loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[voice]")
SFX = [("thin_swoosh.mp3", 0.2, 0.22)] + [("simple_whoosh.mp3", b[2] - TR - 0.05, 0.22) for b in BROLL] + \
      [("soft_pop.mp3", p, 0.55) for p in PUNCH_T[1:]] + [("sparkle.mp3", CTA_T, 0.18)]
mix, base = ["[voice]"], len(TAKES) + 1
for k, (f, t0, v) in enumerate(SFX):
    args += ["-i", os.path.join(AUD, f)]
    ms = int(max(0, t0) * 1000)
    fc.append(f"[{base + k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{k}]")
    mix.append(f"[s{k}]")
if "--no-music" not in sys.argv:
    args += ["-ss", "14.0", "-i", os.path.join(AUD, "music_house.mp3")]
    fc.append(f"[{base + len(SFX)}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{DUR:.2f},"
              f"volume=0.12,afade=t=in:d=0.3,afade=t=out:st={DUR - 0.8:.2f}:d=0.8[mus]")
    mix.append("[mus]")
fc.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.95[aout]")
args += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{DUR:.2f}", OUT]
subprocess.run(args, check=True)
os.remove(vid)
print("done", round(DUR, 2))
