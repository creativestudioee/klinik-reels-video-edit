#!/usr/bin/env python3
"""QuantRadar video 6 (Sinyal varsa radardadır) -> editable AE comp QR6_EDIT."""
import json, os, sys
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "/Users/yasaamedia/Desktop/Elyas/QuantRadaar/6-"
V = ROOT + "/Video"
A = V + "/AE_assets/"
FONT = ImageFont.truetype(os.path.expanduser("~/.reels-tools/fonts/ProximaNova-Bold.otf"), 100)
DUR = 26.66
L1S, L2S, MAXW = 70, 124, 940

def fit(text, size, maxw=MAXW):
    w = FONT.getlength(text) * size / 100 * 0.97
    return size if w <= maxw else int(size * maxw / w)

caps = []
def cap(name, l1, l2, out, y2):
    for t in (l1, l2):
        if t: assert len(t[0].split()) == len(t[1]), (name, t)
    s2 = fit(l2[0], L2S) if l2 else 0
    if l2:
        caps.append(dict(name=name + " L2", text=l2[0], times=l2[1], size=s2, x=540, y=y2, grad=True,
                         **{"in": l2[1][0] - 0.02, "out": out}))
    if l1:
        caps.append(dict(name=name + " L1", text=l1[0], times=l1[1], size=fit(l1[0], L1S), x=540,
                         y=round(y2 - 0.86 * s2) if l2 else y2, grad=False, **{"in": l1[1][0] - 0.02, "out": out}))

MY, AY, RY = 1490, 1715, 1790
cap("C01", ("sinyal varsa", [0.0, 0.5]), ("radardadır.", [0.80]), 1.52, MY)
cap("C03", ("her yerde", [3.28, 3.54]), ("farklı sinyaller.", [3.74, 4.06]), 4.76, AY)
cap("C04", ("peki", [4.78]), ("neden?", [4.98]), 5.50, MY)
cap("C05", ("sinyalin arkasında", [5.54, 6.06]), ("hangi veriler var?", [6.56, 7.02, 7.32]), 7.72, RY)
cap("C06", ("birlikte", [14.04]), ("inceleyebiliyorsun.", [14.50]), 15.40, MY)
cap("C08", ("ama biz sadece", [17.16, 17.32, 17.54]), ("sinyali değil,", [17.94, 18.40]), 18.74, RY)
cap("C09", ("gerekçesini", [18.76]), ("gösteriyoruz.", [19.36]), 20.12, RY)
cap("C10", ("sinyali ezbere", [20.14, 20.48]), ("takip etme.", [20.82, 21.22]), 21.58, RY)
cap("C11", ("analizini", [21.60]), ("incele,", [22.10]), 22.60, MY)
cap("C12", ("kararını", [22.64]), ("kendin ver.", [22.98, 23.30]), 23.46, MY)
cap("C13", ("QuantRadar AI'ı", [23.54, 24.12]), ("3 gün ücretsiz", [24.62, 24.86, 25.00]), 26.15, 1440)

zoom = [(0, 1.54, 1.00, 1.03), (1.54, 4.78, 1.1, 1.1), (4.78, 5.52, 1.05, 1.07), (5.52, 7.74, 1.1, 1.1),
        (7.74, 9.04, 1.0, 1.02), (9.04, 14.40, 1.1, 1.1), (14.40, 17.12, 1.04, 1.06), (17.12, 21.60, 1.1, 1.1),
        (21.60, 22.58, 1.0, 1.03), (22.58, 23.48, 1.05, 1.07), (23.48, DUR, 1.0, 1.04)]
hamScale = []
for a, b, z0, z1 in zoom:
    hamScale += [[a, z0 * 50, "lin"], [b - 0.02, z1 * 50, "hold"]]

aspans = [[1.54, 4.78], [5.52, 7.74], [9.04, 14.40], [17.12, 21.60]]
phones3d = [
    dict(name="3D TELEFON 1 · sinyal akışı (Bildirimler)", scene=3, t0=1.0, a=1.54, b=4.78, x=540, y=800, s=140,
         clips=[["app_bildirim.mp4", 1.0]]),
    dict(name="3D TELEFON 2 · sinyal / güven / zaman dilimi / DNA", scene=5, t0=0.3, a=9.04, b=14.40, x=540, y=690, s=112,
         clips=[["app_aave.mp4", 0.3], ["still_dna.png", 3.48]]),
]
centers = {3: [697, 542], 5: [445, 552]}

AX = (540, 830)
def P(fx, fy): return (220 + fx * 640, 148 + fy * 1364)
def fy_of(y_px): return y_px / 2648.0
def zk(t, s, fx=None, fy=None, T=None):
    if fx is None: return [t, s, list(AX)]
    p = P(fx, fy)
    return [t, s, [round(T[0] - (p[0] - AX[0]) * s / 100, 1), round(T[1] - (p[1] - AX[1]) * s / 100, 1)]]
def pull(a): return [zk(a - 0.1, 300), zk(a + 0.55, 100)]

flats = [
    dict(name="sinyalin arkasındaki veriler (DNA)", file="still_dna.png", a=5.52, b=7.74, remap=None,
         keys=pull(5.52) + [zk(6.30, 100), zk(6.80, 165, 0.5, fy_of(1400), (540, 860)), zk(7.74, 170, 0.5, fy_of(1400), (540, 850))]),
    dict(name="sinyalin gerekçesi (QR AI)", file="still_sent.png", a=17.12, b=21.60, remap=None,
         keys=pull(17.12) + [zk(18.40, 100), zk(18.95, 172, 0.5, fy_of(2210), (540, 900)), zk(20.05, 175, 0.5, fy_of(2210), (540, 895)),
                             zk(20.55, 105), zk(21.60, 108)]),
]
checklist = dict(a=9.04, out=14.00, box=[110, 1250, 970, 1680], first=72, gap=100,
                 rows=[["Sinyal", 9.06], ["Güven skoru", 9.84], ["Zaman dilimi uyumu", 10.84], ["Sinyal DNA analizi", 12.22]])
chips = None
pills = [dict(text="Bitcoin  LONG", color=[0.25, 0.85, 0.55], pos=[300, 520], w=500, rot=-5, a=1.60, b=4.70),
         dict(text="Ethereum  SHORT", color=[1.0, 0.35, 0.38], pos=[770, 1080], w=590, rot=4, a=2.46, b=4.70)]
cta = dict(a=23.48, b=26.20, box=[110, 1180, 970, 1720], btnY=1610, btnT=25.40, btnText="Hemen dene")
walls = [dict(label="HOOK", a=0.0, b=1.54, size=180, rows=[
        [250, -60, -330, True, "SİNYAL VARSA • SİNYAL VARSA • SİNYAL VARSA"],
        [450, -460, -190, False, "RADARDADIR • RADARDADIR • RADARDADIR"],
        [650, -120, -390, True, "SİNYAL VARSA • SİNYAL VARSA • SİNYAL VARSA"]])]
covers = [dict(a=15.48, b=17.12, title="RADARDADIR.", size=150, y=620, sub="SİNYAL VARSA  •  QUANTRADAR AI")]
masks = [["mask_A.mp4", 0.0, 0.0, 1.54, "HOOK"], ["mask_B.mp4", 15.40, 15.48, 17.12, "KAPAK"]]
logos = [dict(a=7.74, b=9.04, iconY=170, iconS=44, textY=380, size=84),
         dict(a=23.48, b=26.10, iconY=215, iconS=46, textY=0, size=0, noText=True)]
cards = []
footers = [[5.42, 7.84], [17.02, 21.70]]

W, PO, MP, SP, TH = "simple_whoosh.mp3", "soft_pop.mp3", "minimal_pop.mp3", "sparkle.mp3", "thin_swoosh.mp3"
sfx = [[TH, 0.02, -18], [W, 1.46, -15], [PO, 1.60, -12], [PO, 2.46, -12], [MP, 4.98, -14], [W, 5.44, -16],
       [MP, 6.30, -15], [SP, 7.74, -17], [W, 8.96, -15], [PO, 9.06, -12], [PO, 9.84, -12], [PO, 10.84, -12],
       [PO, 12.22, -12], [SP, 15.48, -17], [TH, 17.04, -17], [MP, 18.40, -15], [TH, 21.52, -18], [SP, 23.48, -17],
       [PO, 25.40, -12], [SP, 26.10, -16]]

D = dict(dur=DUR, fps=25, compName="QR6_EDIT", tag="QR6", ham=V + "/Ham.mp4", assets=A, log=V + "/ae_build_log.txt",
         aep=ROOT + "/PSD/QR6_AE.aep", phoneAep="/Users/yasaamedia/Desktop/Elyas/QuantRadaar/3-Video/PSD/Phone.aep",
         grad=[[0.42, 0.88, 1.0], [0.56, 0.38, 1.0]], navy=[0.02, 0.027, 0.075],
         violet=[0.49, 0.30, 1.0], cyan=[0.18, 0.77, 1.0], glassCol=[0.09, 0.07, 0.22],
         caps=caps, hamScale=hamScale, aspans=aspans, phones3d=phones3d, centers=centers, flats=flats,
         checklist=checklist, chips=chips, pills=pills, cta=cta, walls=walls, covers=covers, masks=masks, logos=logos,
         cards=cards, footers=footers, sfx=sfx, end=dict(fadeA=26.05, logoA=26.12),
         music=dict(file="music_house.mp3", offset=14.0, db=-19))

helpers = open(os.path.join(HERE, "..", "qr4_lib.jsx"), encoding="utf-8").read().split("    // ---------- build ----------")[0]
build = open(os.path.join(HERE, "qr6_build_part.jsx"), encoding="utf-8").read()
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "qr6_build.jsx")
with open(out, "w", encoding="utf-8-sig") as f:
    f.write("var D = " + json.dumps(D, ensure_ascii=False) + ";\n" + helpers + build)
print("captions", len(caps), "->", out)
