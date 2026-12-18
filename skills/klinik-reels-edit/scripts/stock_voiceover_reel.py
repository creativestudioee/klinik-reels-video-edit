"""Stock-footage short over a voiceover: orthodontist symptoms list.
Usage: ortho.py <out.mp4> [--no-music] [--preview]"""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.expanduser("~/.claude/skills/klinik-reels-edit/scripts"))
import v2text as T
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bite

TOOLS = os.path.expanduser("~/.reels-tools")
FF = os.path.join(TOOLS, "bin", "ffmpeg")
AUD = os.path.join(TOOLS, "audio")
S = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STOCK = os.path.join(S, "ortho", "stock")
VO = os.path.expanduser("~/Downloads/ElevenLabs_2026-11-02T07_17_42_Ahmet Vural_ivc_sp100_s50_sb75_v4.mp3")
OUT = sys.argv[1]
PREVIEW = "--preview" in sys.argv
NO_SUBS = "--no-subs" in sys.argv
W, H, FPS = 1080, 1920, 25
DUR = 17.71
NF = int(DUR * FPS)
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

class Pipe:
    def __init__(self, path, ss):
        self.args = [FF, "-v", "error", "-ss", str(ss), "-i", path, "-an", "-vf",
                     f"fps={FPS},scale={BW}:{BH}:force_original_aspect_ratio=increase:flags=lanczos,"
                     f"crop={BW}:{BH},format=rgb24", "-f", "rawvideo", "-"]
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

# (clip id, source start, timeline start, timeline end, zoom from, zoom to, focus y)
SHOTS = [
    ("9479667", 0.4, 0.00, 1.80, 1.00, 1.06, 0.45),   # mother & daughter
    ("7350545", 1.0, 1.80, 3.62, 1.06, 1.00, 0.40),   # child looking up, thinking
    ("6630290", 3.6, 3.62, 4.56, 1.00, 1.06, 0.50),   # crossbite: teeth model biting
    ("6630294", 3.0, 4.56, 5.42, 1.04, 1.00, 0.50),   # open bite: model opening
    ("6502000", 7.0, 5.42, 7.40, 1.00, 1.06, 0.45),   # jaw position: x-ray
    ("7330440", 0.3, 7.40, 8.20, 1.00, 1.05, 0.42),   # asymmetries: face
    ("12750790", 0.3, 8.20, 10.10, 1.00, 1.06, 0.35), # sleeping
    ("5184343", 3.0, 10.10, 11.86, 1.00, 1.05, 0.40), # tired child
    ("5518698", 6.9, 11.86, 13.32, 1.05, 1.00, 0.42), # tongue thrust: tongue out
    ("7803105", 2.0, 13.32, 15.32, 1.00, 1.06, 0.40), # dental check
    ("7803513", 1.0, 15.32, DUR, 1.06, 1.00, 0.45),   # orthodontist visit
]
XF = 0.12  # half crossfade
PIPES = [Pipe(os.path.join(STOCK, f"{c}.mp4"), ss - XF) for c, ss, *_ in SHOTS]

def shot_frame(k, n, t):
    c, ss, t0, t1, z0, z1, fy = SHOTS[k]
    src = PIPES[k].get(max(0, n - round((t0 - XF) * FPS)))
    z = lerp(z0, z1, smooth((t - t0) / (t1 - t0))) * 1.0
    # slight extra push on entry for a smooth "slide-in" feel
    z *= 1 + 0.04 * (1 - ease((t - t0 + XF) / 0.5))
    bw = 1 / z
    left = 0.5 - bw / 2
    top = clamp(fy - bw / 2, 0, 1 - bw)
    return src.crop((int(left * BW), int(top * BH), int((left + bw) * BW), int((top + bw) * BH))).resize((W, H), Image.LANCZOS)

def picture(n, t):
    k = max(i for i, s in enumerate(SHOTS) if t >= s[2] - (XF if i else 0))
    img = shot_frame(k, n, t)
    if k + 1 < len(SHOTS) and t > SHOTS[k + 1][2] - XF:
        nxt = shot_frame(k + 1, n, t)
        img = Image.blend(img, nxt, smooth((t - (SHOTS[k + 1][2] - XF)) / (2 * XF)))
    return img

# bottom vignette so captions read on bright footage
VIG = Image.new("RGBA", (W, H), (0, 0, 0, 0))
_d = ImageDraw.Draw(VIG)
for y in range(1000, H):
    _d.line((0, y, W, y), fill=(4, 8, 20, int(150 * smooth((y - 1000) / 700))))

def glass(canvas, box, r=46, e=1.0, tint=0.13, col=(200, 215, 255)):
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
    sm.paste(m, (60, 60))
    sh.putalpha(sm.filter(ImageFilter.GaussianBlur(24)).point(lambda v: int(v * 0.45 * e)))
    canvas.alpha_composite(sh, (x0 - 60, y0 - 50))
    panel = region.convert("RGBA")
    panel.putalpha(m.point(lambda v: int(v * e)))
    ImageDraw.Draw(panel).rounded_rectangle((1, 1, size[0] - 2, size[1] - 2), r, outline=(255, 255, 255, int(85 * e)), width=2)
    canvas.alpha_composite(panel, (x0, y0))

def W_(*p):
    return list(p)

CAPS = [
    (0.00, 1.40, [(72, None, W_(("what", 0.0), ("would", 0.2), ("i", 0.34), ("see", 0.46))),
                  (110, "grad", W_(("in", 0.72), ("my", 0.84), ("child", 0.98)))]),
    (1.40, 3.62, [(64, None, W_(("to", 1.4), ("immediately", 1.62), ("go", 2.08), ("to", 2.4))),
                  (110, "grad", W_(("an", 2.54), ("orthodontist?", 2.66)))]),
    (13.32, 15.32, [(72, None, W_(("if", 13.4), ("your", 13.68), ("child", 13.84), ("has", 14.14))),
                    (110, "grad", W_(("a", 14.36), ("different", 14.46), ("bite,", 14.72)))]),
]
END = (15.32, 99, [(62, None, W_(("you", 15.38), ("must", 15.52), ("definitely", 15.72), ("go", 16.2))),
                   (104, "grad", W_(("to", 16.54), ("an", 16.7), ("orthodontist.", 16.82)))], {"hold": True})

# symptoms: (start, end, text)
SYMPTOMS = [(3.90, 4.56, ["crossbite"]), (4.56, 5.52, ["open", "bite"]),
            (5.52, 7.52, ["jaw", "position"]), (7.52, 8.26, ["asymmetries"]),
            (8.26, 10.18, ["mouth", "open", "at", "night"]), (10.18, 11.92, ["dark", "circles"]),
            (11.92, 13.30, ["tongue", "thrust"])]
WORD_T = {"position": 5.9, "mouth": 9.0, "open": 9.22, "at": 9.54,
          "night": 9.66, "mouth_": 0, "circles": 10.52, "thrust": 12.38, "bite": 5.02}

def draw_symptom(out, t):
    idx = [i for i, s in enumerate(SYMPTOMS) if s[0] <= t < s[1]]
    if not idx:
        return
    i = idx[0]
    s0, s1, words = SYMPTOMS[i]
    ws = []
    for j, w in enumerate(words):
        tin = s0 if j == 0 else max(s0, WORD_T.get(w, s0 + 0.15 * j))
        if i == 1 and w == "open":
            tin = 4.58
        ws.append((w + ("?" if j == len(words) - 1 else ""), tin))
    size = 128
    while sum(T.text_width(w, size) for w, _ in ws) + 0.22 * size * (len(ws) - 1) > 940:
        size -= 4
    T.draw_block(out, (s0, s1, [(58, "soft", [(f"{i + 1:02d} / 07", s0)]), (size, "grad", ws)]), t, 540, 1480)
    # progress dots
    y = 1660
    for k in range(7):
        x = 540 + (k - 3) * 44
        on = k <= i
        p = ease((t - SYMPTOMS[k][0]) / 0.3) if on else 0
        r = 9 if k != i else 9 + 3 * p
        col = (int(lerp(255, 120, p)), int(lerp(255, 170, p)), 255, int(lerp(90, 255, p)))
        ImageDraw.Draw(out).ellipse((x - r, y - r, x + r, y + r), fill=col)

CARD = (140, 300, 940, 840)
LABELS = {"cross": "lower front teeth bite in front", "open": "front teeth don't meet"}

def draw_bite(out, t):
    """Animated bite diagram on a glass card during crossbite (3.62) / open bite (4.56)."""
    if not (3.62 <= t < 5.42):
        return
    e = ease((t - 3.62) / 0.35) * (1 - smooth((t - 5.26) / 0.16))
    glass(out, CARD, e=e, tint=0.55, col=(14, 22, 46))
    if t < 4.56:
        mode, close, hl = "cross", ease((t - 3.80) / 0.40), ease((t - 4.18) / 0.25)
    else:
        mode = "open"
        reopen = smooth((t - 4.56) / 0.12)                   # jaw opens, then closes again
        close = (1 - reopen) if t < 4.70 else ease((t - 4.70) / 0.35)
        hl = ease((t - 5.02) / 0.22)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dg = bite.draw(mode, close, hl)
    lay.alpha_composite(dg, (int(540 - dg.width / 2), CARD[1] + 22))
    lab = T.sprite(LABELS[mode], 46, "soft")[0]
    le = ease((t - (4.18 if mode == "cross" else 5.02)) / 0.3)
    if le > 0 and not NO_SUBS:
        lay.alpha_composite(T.enter(lab.copy(), 40, le), (int(540 - lab.width / 2), CARD[3] - 92 + int((1 - le) * 14)))
    dy = int((1 - e) * 40)
    lay = lay.transform(lay.size, Image.AFFINE, (1, 0, 0, 0, 1, -dy)) if dy else lay
    out.alpha_composite(_fade(lay, e))

def _fade(img, a):
    if a >= 1:
        return img
    img = img.copy()
    img.putalpha(img.getchannel("A").point(lambda v: int(v * a)))
    return img

def frame(n):
    t = n / FPS
    out = picture(n, t).convert("RGBA")
    if NO_SUBS:  # clean version: picture + bite diagrams only
        draw_bite(out, t)
        out = out.convert("RGB")
        return Image.blend(out.filter(ImageFilter.GaussianBlur(26)), out, ease(t / 0.32)) if t < 0.32 else out
    out.alpha_composite(VIG)
    for b in CAPS:
        T.draw_block(out, b, t, 540, 1480)
    draw_bite(out, t)
    draw_symptom(out, t)
    if t >= 15.2:
        glass(out, (90, 1340, 990, 1660), e=ease((t - 15.22) / 0.4))
        T.draw_block(out, END, t, 540, 1500)
    out = out.convert("RGB")
    if t < 0.32:
        out = Image.blend(out.filter(ImageFilter.GaussianBlur(26)), out, ease(t / 0.32))
    return out

vid = OUT + ".video.mp4"
enc = subprocess.Popen([FF, "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-vf", "eq=saturation=1.04:contrast=1.03", "-c:v", "libx264",
                        "-preset", "veryfast" if PREVIEW else "slow", "-crf", "22" if PREVIEW else "16",
                        "-pix_fmt", "yuv420p", vid], stdin=subprocess.PIPE)
for n in range(NF):
    enc.stdin.write(frame(n).tobytes())
enc.stdin.close()
enc.wait()

# ---- audio: voiceover + soft SFX + music ----
SFX = [("thin_swoosh.mp3", 0.05, 0.22)] + \
      [("simple_whoosh.mp3", s[2] - 0.2, 0.22) for s in SHOTS[1:]] + \
      [("soft_pop.mp3", s[0], 0.6) for s in SYMPTOMS] + [("sparkle.mp3", 15.3, 0.18)]
args = [FF, "-y", "-v", "error", "-i", vid, "-i", VO]
fc = ["[1:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[voice]"]
mix = ["[voice]"]
for k, (f, t0, v) in enumerate(SFX):
    args += ["-i", os.path.join(AUD, f)]
    ms = int(max(0, t0) * 1000)
    fc.append(f"[{2 + k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{k}]")
    mix.append(f"[s{k}]")
if "--no-music" not in sys.argv:
    args += ["-ss", "14.0", "-i", os.path.join(AUD, "music_house.mp3")]
    fc.append(f"[{2 + len(SFX)}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{DUR},"
              f"volume=0.15,afade=t=in:d=0.3,afade=t=out:st={DUR - 0.8:.2f}:d=0.8[mus]")
    mix.append("[mus]")
fc.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=longest,atrim=0:{DUR},alimiter=limit=0.95[aout]")
args += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), OUT]
subprocess.run(args, check=True)
os.remove(vid)
print("done")
