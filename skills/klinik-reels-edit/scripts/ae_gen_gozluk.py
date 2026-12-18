"""Turn the gozluk.py edit into keyframe data + an ExtendScript that builds it as an editable AE comp.
Usage: gen_ae.py <out.jsx>"""
import json, math, os, sys

G = os.path.dirname(os.path.abspath(__file__))
OUTJSX = sys.argv[1]
src = open(os.path.join(G, "gozluk.py"), encoding="utf-8").read().split('if "--frames" in sys.argv')[0]
sys.argv = ["gozluk.py", "/dev/null"]
ns = {"__file__": os.path.join(G, "gozluk.py"), "__name__": "gozluk_data"}
exec(compile(src, "gozluk.py", "exec"), ns)
T, FPS, DUR = ns["T"], ns["FPS"], ns["DUR"]
ease, smooth, lerp, clamp = ns["ease"], ns["smooth"], ns["lerp"], ns["clamp"]
A = "/Users/yasaamedia/Desktop/Elyas/VURAL/Gözlük/v.deo/AE_assets/"
HAM = ns["HAM"]
F = 1 / FPS

def asc(size):
    return T.font(size).getmetrics()[0]

def rgb(c):
    return [round(v / 255, 4) for v in c]

def frames(a, b, step=2):
    n0, n1 = math.ceil(a * FPS - 1e-6), math.floor(b * FPS + 1e-6)
    ts = [n / FPS for n in range(n0, n1 + 1, step)]
    if ts and ts[-1] < b - 1e-6:
        ts.append(n1 / FPS)
    return ts

def r4(x):
    return round(x, 4)

D = {"dur": DUR, "fps": FPS, "ham": HAM, "assets": A,
     "green": [rgb(ns["GREEN_TOP"]), rgb(ns["GREEN_BOT"])], "glassCol": rgb(ns["GLASS_COL"]), "deep": rgb(ns["DEEP_GREEN"])}

# ---- speaker zoom (scale 50*z, anchor top-centre) ----
zk = []
CUTS, ZOOMS = ns["CUTS"], ns["ZOOMS"]
for k in range(len(ZOOMS)):
    a, b = CUTS[k], CUTS[k + 1]
    z0, z1 = ZOOMS[k]
    zk.append([r4(a), r4(50 * z0), "ease"])
    zk.append([r4(min(b, DUR) - F), r4(50 * z1), "hold"])
D["hamScale"] = zk
D["cuts"] = CUTS[1:-1]
D["rack"] = [[19.6, 0, "lin"], [20.1, 9, "lin"], [20.62, 9, "lin"], [20.87, 0, "lin"]]

# ---- hook wall ----
WALL_SIZE = 210
ww = T.font(WALL_SIZE).getlength("NEDEN?") + 2 * T.font(WALL_SIZE).getlength(" ")
rows = []
for r in range(9):
    dirn = 1 if r % 2 else -1
    off = (r * 173) % ww
    x0 = -0.5 * ww - off if dirn == 1 else -1.5 * ww - off
    y = -60 + r * 236 + asc(WALL_SIZE)
    rows.append({"glass": bool(r % 2), "x0": r4(x0), "x1": r4(x0 - dirn * 240 * 3.25), "y": y})
D["wall"] = {"size": WALL_SIZE, "rows": rows, "end": CUTS[1], "text": "  ".join(["NEDEN?"] * 6)}

# ---- B-roll ----
TR = ns["TR"]
br = []
for f, ss, a, b, z0, z1, ax in ns["BROLL"]:
    slow = 1.3 if f == "d0110.mp4" else 1.0
    start = (a - TR) - slow * (ss - TR) if slow != 1 else a - ss
    pk, ok = [], []
    for t in frames(a - TR, b + TR, 3):
        z = lerp(z0, z1, smooth((t - a) / (b - a)))
        tp = clamp(0.52 - 0.5 / z, 0, 1 - 1 / z)
        p_in = ease((t - (a - TR)) / TR)
        off = 90 * (1 - p_in)
        dx, dy = (off, 0) if ax == "x" else (0, off)
        pk.append([r4(t), [r4(540 + dx), r4(-tp * z * 1920 + dy)], r4(1080 / 1296 * 100 * z)])
    for t in frames(a - TR, b + TR, 1):
        al = min(ease((t - (a - TR)) / TR), 1 - smooth((t - b) / TR))
        if t < a + 0.01 or t > b - 0.01:
            ok.append([r4(t), r4(100 * clamp(al))])
    br.append({"file": f, "start": r4(start), "stretch": slow * 100, "in": r4(a - TR), "out": r4(b + TR), "keys": pk, "op": ok})
D["broll"] = br

# ---- magnifiers ----
def mag_data(name, a, b, cxf, cyf, r, zoom, label, below):
    ks = []
    for t in frames(a - 0.05, b + 0.25, 2):
        e = ease((t - a) / 0.4) * (1 - smooth((t - b + 0.05) / 0.25))
        cx, cy = cxf(t), cyf(t)
        rr = max(4, r * lerp(0.6, 1.0, e))
        k = {"t": r4(t), "c": [r4(cx), r4(cy)], "rr": r4(rr), "m": r4(lerp(100, zoom * 100, e)), "e": r4(e)}
        if label:
            lw = T.text_width("3.5x", 64)
            k["lab"] = [r4(cx - rr - 0.45 * (lw + 45) + 22), r4(cy - rr - 50 + 22 + asc(64))]
        ks.append(k)
    return {"name": name, "in": r4(a - 0.05), "out": r4(b + 0.25), "keys": ks, "label": label, "a": a, "below": below}

def z_at(t):
    k = max(i for i, c in enumerate(CUTS[:-1]) if t >= c - 1e-6)
    return lerp(*ZOOMS[k], smooth((t - CUTS[k]) / (CUTS[k + 1] - CUTS[k])))

D["mags"] = [
    mag_data("Lup büyüteç", 4.82, 5.62, lambda t: ns["to_out"](0.515, 0.595, z_at(t))[0],
             lambda t: ns["to_out"](0.515, 0.595, z_at(t))[1], 190, 2.0, False, True),
    mag_data("Büyüterek büyüteç", 16.55, 18.25, lambda t: lerp(790, 845, smooth((t - 16.55) / 1.2)), lambda t: 1160, 215, 2.4, True, False),
]

# ---- glass panels ----
def panel(name, box, tin, din, tout, dout):
    ks = []
    for t in frames(tin, tin + din, 1) + frames(tout, tout + dout, 1):
        e = ease((t - tin) / din) * (1 - smooth((t - tout) / dout))
        ks.append([r4(t), r4((1 - e) * 40), r4(100 * e)])
    return {"name": name, "box": box, "in": r4(tin), "out": r4(tout + dout), "keys": ks}

CL_IN, CL_OUT = ns["CL_IN"], ns["CL_OUT"]
GT, CTA_T = ns["GLASS_T"], ns["CTA_T"]
D["panels"] = [panel("Checklist panel", [90, 1290, 990, 1730], CL_IN, 0.4, CL_OUT, 0.25),
               panel("Glass panel", [80, 1335, 1000, 1630], GT[0] - 0.1, 0.35, GT[1], 0.2),
               panel("CTA panel", [70, 1230, 1010, 1720], CTA_T - 0.1, 0.4, 33.95, 0.4)]

# ---- captions: one text layer per line, word build via Index range selector ----
def block_layers(block, cy, tag, hold=False):
    start, end, lines = block[:3]
    hold = hold or (len(block) > 3 and block[3].get("hold"))
    out = []
    overlap = 0.12 * max(s for s, _, _ in lines) if len(lines) > 1 else 0
    heights = [s * (0.95 if i == 0 else 1.0) for i, (s, _, _) in enumerate(lines)]
    y = cy - (sum(heights) - overlap) / 2
    for li, (size, style, words) in enumerate(lines):
        out.append({"name": f"{tag} L{li + 1}", "text": " ".join(w for w, _ in words), "size": size, "grad": style == "grad",
                    "x": 540, "y": r4(y - size * 0.18 + asc(size)), "times": [r4(t) for _, t in words],
                    "in": r4(start), "out": r4(min(end, DUR)), "hold": bool(hold), "just": "c"})
        y += heights[li] - (overlap if li == 0 else 0)
    return out

caps = []
for i, b in enumerate(ns["BLOCKS"]):
    cy = ns["CTA_Y"] if b[0] > CTA_T else 1480
    caps += block_layers(b, cy, f"CAP {i + 1:02d}")
caps += block_layers(ns["BRAND"], 1335, "BRAND Vural Diş Kliniği", hold=True)
D["caps"] = caps

# ---- check list rows ----
rowsd = []
for i, (tin, txt) in enumerate(ns["ROWS"]):
    cy = 1385 + i * 150
    ks = []
    for t in frames(tin - 0.1, tin + 0.5, 1):
        er = ease((t - tin + 0.1) / 0.3)
        et = clamp((t - tin - 0.05) / 0.45)
        ks.append({"t": r4(t), "er": r4(er), "fs": r4(100 * lerp(0.6, 1.0, ease(et * 1.6))), "fo": r4(100 * clamp(et * 2)),
                   "tick": r4(100 * clamp((et - 0.25) / 0.75))})
    rowsd.append({"cy": cy, "tin": tin, "keys": ks,
                  "text": {"name": f"Check {i + 1} text", "text": txt, "size": 58, "grad": False, "x": 245,
                           "y": r4(cy - 58 * 0.68 + asc(58)), "times": [r4(tin)] * len(txt.split()),
                           "in": r4(tin - 0.01), "out": r4(CL_OUT + 0.25), "hold": True, "just": "l"}})
D["rows"] = rowsd
D["clOut"] = [CL_OUT, 0.25]

# ---- audio ----
PUNCH_T, ROWS = ns["PUNCH_T"], ns["ROWS"]
SFX = [("thin_swoosh.mp3", 0.2, 0.22), ("simple_whoosh.mp3", 3.15, 0.2), ("sparkle.mp3", 4.85, 0.15), ("sparkle.mp3", 16.6, 0.15)] + \
      [("simple_whoosh.mp3", b[2] - TR - 0.05, 0.22) for b in ns["BROLL"]] + [("soft_pop.mp3", r[0], 0.5) for r in ROWS] + \
      [("soft_pop.mp3", p, 0.45) for p in PUNCH_T[1:] if not CL_IN <= p <= CL_OUT] + [("sparkle.mp3", CTA_T, 0.18)]
D["sfx"] = [[f, r4(t), r4(20 * math.log10(v))] for f, t, v in SFX]
D["music"] = {"file": "music_house.mp3", "offset": 14.0, "db": r4(20 * math.log10(0.12))}

data = "var D = " + json.dumps(D, ensure_ascii=False) + ";\n"
lib = open(os.path.join(G, "ae_build_lib.jsx"), encoding="utf-8").read()
open(OUTJSX, "w", encoding="utf-8-sig").write(data + lib)
print("caps", len(caps), "broll", len(br), "sfx", len(SFX))
