"""Ronaldo teeth video -> editable AE comp: hand-tracked photo cards, teeth close-ups, v2 captions, jump-cut zooms.
Usage: gen_ronaldo.py <out.jsx>"""
import json, math, os, sys
sys.path.insert(0, os.path.expanduser("~/.claude/skills/klinik-reels-edit/scripts"))
import v2text as T

R = os.path.dirname(os.path.abspath(__file__))
G = os.path.join(os.path.dirname(R), "g")
OUTJSX = sys.argv[1]
VID = "/Users/yasaamedia/Desktop/Elyas/VURAL/Ronaldı/Video/"
A = VID + "AE_assets/"
FPS, DUR = 24, 32.0
T.init(os.path.expanduser("~/.reels-tools/fonts/ProximaNova-Bold.otf"))
GREEN = [(122, 183, 142), (44, 68, 56)]  # Vural logo: VD mark -> wordmark green
T.gradient_fill.__defaults__ = tuple(GREEN)

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def ease(p):
    return 1 - (1 - clamp(p)) ** 3

def smooth(p):
    p = clamp(p)
    return p * p * (3 - 2 * p)

def lerp(a, b, p):
    return a + (b - a) * p

def r4(x):
    return round(x, 4)

def asc(size):
    return T.font(size).getmetrics()[0]

def rgb(c):
    return [round(v / 255, 4) for v in c]

def frames(a, b, step=1):
    n0, n1 = math.ceil(a * FPS - 1e-6), math.floor(b * FPS + 1e-6)
    ts = [n / FPS for n in range(n0, n1 + 1, step)]
    if ts and ts[-1] < n1 / FPS:
        ts.append(n1 / FPS)
    return ts

D = {"dur": DUR, "fps": FPS, "ham": VID + "Ham.mp4", "assets": A, "green": [rgb(c) for c in GREEN],
     "proj": VID + "Ronaldo_edit.aep", "log": VID + "ae_build_log.txt"}

# ---- jump cuts (scdet) -> alternating framing ----
CUTS = [0.0, 3.25, 6.1667, 7.625, 9.9583, 13.6667, 15.625, 16.7083, 17.6667, 18.5833, 22.6667, 27.9583, 29.8333, DUR]
zk = []
for k in range(len(CUTS) - 1):
    z0, z1 = (1.00, 1.04) if k % 2 == 0 else (1.09, 1.12)
    zk.append([r4(CUTS[k]), r4(50 * z0), "ease"])
    zk.append([r4(CUTS[k + 1] - 1 / FPS), r4(50 * z1), "hold"])
D["hamScale"] = zk
D["cuts"] = CUTS[1:-1]

# ---- hand tracking (Vision hand pose, 1080x1920 space) -> card keys in Ham layer space (x2) ----
HANDS = json.load(open(os.path.join(R, "hands.json")))

def palms(n):
    out = []
    for h in HANDS.get(f"{n + 1:04d}.jpg", []):
        ps = [h[k] for k in h if (k.endswith("MCP") or k.endswith("WRI")) and h[k][2] > 0.3]
        if len(ps) >= 3:
            out.append((sum(p[0] for p in ps) / len(ps) * 1080, sum(p[1] for p in ps) / len(ps) * 1920))
    return out

def track(t0, t1, side):
    pts, last = [], None
    for n in range(int(t0 * FPS) - 3, int(t1 * FPS) + 4):
        cand = [p for p in palms(n) if (p[0] > 540) == (side == "R") and p[1] < 1600]
        if cand:
            last = min(cand, key=lambda p: math.dist(p, last)) if last else cand[0]
        pts.append((n, last))
    first = next(p for _, p in pts if p)
    pts = [(n, p or first) for n, p in pts]
    sm = {}
    for i, (n, _) in enumerate(pts):
        w = [p for _, p in pts[max(0, i - 2):i + 3]]
        sm[n] = (sum(p[0] for p in w) / len(w), sum(p[1] for p in w) / len(w))
    return sm

def hand_card(name, file, t0, t1, side, scale, rot, label):
    sm = track(t0, t1, side)
    S = 2 * scale * 100
    pos, sc, ro = [], [], []
    for t in frames(t0, t1, 2):
        x, y = sm[int(round(t * FPS))]
        pos.append([r4(t), [r4(x * 2), r4((y - 40) * 2)]])
    for t in frames(t0, t0 + 0.32, 1) + frames(t1 - 0.2, t1, 1):
        e = ease((t - t0) / 0.32) * (1 - smooth((t - (t1 - 0.2)) / 0.2))
        sc.append([r4(t), [r4(S * e), r4(S * e)]])
        ro.append([r4(t), r4(rot + (1 - ease((t - t0) / 0.32)) * rot * 2.5)])
    return {"name": name, "file": file, "in": r4(t0), "out": r4(t1), "pos": pos, "scale": sc, "rot": ro, "label": label}

D["hands"] = [
    hand_card("ESKİ dişler (sağ el)", "ronaldo_eski.png", 0.25, 1.80, "R", 0.40, -5, "ESKİ"),
    hand_card("YENİ dişler (sol el)", "ronaldo_yeni.png", 2.30, 3.20, "L", 0.40, 5, "YENİ"),
    hand_card("ESKİ (iki el)", "ronaldo_eski.png", 13.72, 15.05, "L", 0.31, -5, "ESKİ"),
    hand_card("YENİ (iki el)", "ronaldo_yeni.png", 13.80, 15.05, "R", 0.31, 5, "YENİ"),
]

# ---- teeth close-up cards ----
def closeup(name, file, t0, t1, ring=None):
    pos, sc, op = [], [], []
    for t in frames(t0, t0 + 0.4, 1):
        e = ease((t - t0) / 0.4)
        pos.append([r4(t), [540, r4(1050 + 70 * (1 - e))]])
        op.append([r4(t), r4(100 * e)])
    sc = [[r4(t0), [94, 94]], [r4(t0 + 0.4), [100, 100]], [r4(t1), [104, 104]]]
    op += [[r4(t1 - 0.25), 100], [r4(t1), 0]]
    return {"name": name, "file": file, "in": r4(t0), "out": r4(t1), "pos": pos, "scale": sc, "op": op, "ring": ring}

D["close"] = [
    closeup("Eski dişler yakın (çapraşıklık)", "eski_dis_yakin.png", 8.15, 13.62, {"t": 11.28, "at": [306, 221], "d": 124}),
    closeup("Yeni dişler yakın (kaplama)", "yeni_dis_yakin.png", 18.62, 22.62),
]

# ---- captions ----
WORDS = json.load(open(os.path.join(R, "words.json")))
PHRASES = [  # (line1, punch line2, source tokens)
    ("bu ronaldo'nun", "eski dişleri,", 5), ("bu da", "yeni dişleri.", 4), ("ikisinin arasındaki", "fark neler?", 4),
    ("şimdi onları konuşalım.", None, 3), ("ronaldo'nun eski dişlerinde", None, 4), ("öncelikle göze çarpan", "çapraşıklıklar,", 4),
    ("özellikle ön bölgede", None, 3), ("bir diş, biraz daha", "geride", 5), ("diğer dişlerden,", None, 2),
    ("", "tel tedavi süreci", 3), ("görülmüş ve", None, 2), ("ondan sonra", "bu hale gelmiş.", 5), ("son yıllarda da", None, 3),
    ("fotoğraflardan gördüğüm kadarıyla", None, 3), ("bir", "kaplama tedavisi", 3), ("görmüş sanırsam.", None, 2),
    ("biraz benim tercihime göre", None, 4), ("", "beyaz", 1), ("tabii ama", None, 2), ("kendi doğal diş formuyla", None, 4),
    ("da uyumlu olduğu için", None, 4), ("kendi yüz yapısına", "yakışan sonuç", 5), ("var aslında.", None, 2),
]
blocks, i = [], 0
for l1, l2, n in PHRASES:
    t1, t2 = l1.split(), (l2.split() if l2 else [])
    ws = WORDS[i:i + n]
    i += n
    d = len(t1) + len(t2)
    tins = [ws[min(n - 1, int(j * n / d))]["s"] for j in range(d)]
    hk = not blocks
    lines = []
    if t1:
        lines.append([86 if hk else (70 if t2 else 74), None, list(zip(t1, tins[:len(t1)]))])
    if t2:
        lines.append([124 if hk else 118, "grad", list(zip(t2, tins[len(t1):]))])
    for ln in lines:
        while sum(T.text_width(w, ln[0]) for w, _ in ln[2]) + 0.22 * ln[0] * (len(ln[2]) - 1) > 900:
            ln[0] -= 4
    blocks.append([ws[0]["s"] - 0.04, None, lines])
assert i == len(WORDS), (i, len(WORDS))
for k, b in enumerate(blocks):
    b[1] = blocks[k + 1][0] if k + 1 < len(blocks) else DUR

caps = []
for k, (start, end, lines) in enumerate(blocks):
    overlap = 0.12 * max(s for s, _, _ in lines) if len(lines) > 1 else 0
    heights = [s * (0.95 if j == 0 else 1.0) for j, (s, _, _) in enumerate(lines)]
    y = 1480 - (sum(heights) - overlap) / 2
    for li, (size, style, words) in enumerate(lines):
        caps.append({"name": f"CAP {k + 1:02d} L{li + 1}", "text": " ".join(w for w, _ in words), "size": size, "grad": style == "grad",
                     "x": 540, "y": r4(y - size * 0.18 + asc(size)), "times": [r4(t) for _, t in words],
                     "in": r4(start), "out": r4(min(end, DUR)), "hold": k == len(blocks) - 1, "just": "c"})
        y += heights[li] - (overlap if li == 0 else 0)
D["caps"] = caps
PUNCH_T = [b[0] for b in blocks if len(b[2]) > 1]

# ---- audio ----
SFX = [("thin_swoosh.mp3", 0.15, 0.22)] + [("simple_whoosh.mp3", h["in"] - 0.05, 0.2) for h in D["hands"][1:3]] + \
      [("simple_whoosh.mp3", c["in"] - 0.05, 0.22) for c in D["close"]] + [("soft_pop.mp3", 11.28, 0.5)] + \
      [("soft_pop.mp3", p, 0.4) for p in PUNCH_T[1:]] + [("sparkle.mp3", 18.7, 0.18), ("sparkle.mp3", 23.8, 0.15)]
D["sfx"] = [[f, r4(max(0, t)), r4(20 * math.log10(v))] for f, t, v in SFX]
D["music"] = {"file": "music_house.mp3", "offset": 14.0, "db": r4(20 * math.log10(0.12))}

lib = open(os.path.join(G, "ae_build_lib.jsx"), encoding="utf-8").read()
helpers = lib.split("    // ---------- build ----------")[0].replace('"/tmp/ae_build_log.txt"', "D.log").replace('f.encoding = "UTF-8";\n        f.open("w");', 'f.open("w");\n        f.encoding = "UTF-8";')
build = open(os.path.join(R, "ronaldo_build.jsx"), encoding="utf-8").read()
open(OUTJSX, "w", encoding="utf-8-sig").write("var D = " + json.dumps(D, ensure_ascii=False) + ";\n" + helpers + build)
print("caps", len(caps), "hands", len(D["hands"]), "sfx", len(SFX))
