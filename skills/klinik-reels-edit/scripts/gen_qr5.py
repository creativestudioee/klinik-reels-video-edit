#!/usr/bin/env python3
"""QuantRadar video 5 (Erken Uyarı / Sinyal DNA) -> editable AE comp QR5_EDIT."""
import json, os, sys
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "/Users/yasaamedia/Desktop/Elyas/QuantRadaar/5-"
V = ROOT + "/Video"
A = V + "/AE_assets/"
FONT = ImageFont.truetype(os.path.expanduser("~/.reels-tools/fonts/ProximaNova-Bold.otf"), 100)
DUR = 46.84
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
cap("C01", ("erken uyarı", [0.0, 0.5]), ("ve sinyal DNA'sı.", [0.78, 1.32, 1.94]), 2.64, MY)
cap("C02", ("erken uyarı", [3.80, 4.10]), ("sistemine", [4.32]), 4.76, AY)
cap("C03", ("şimdi bir", [4.78, 4.98]), ("bakalım.", [5.12]), 5.48, AY)
cap("C04", ("burada", [5.56]), ("AI skorunu", [5.86, 6.36]), 6.96, RY)
cap("C05", ("ve sinyal", [6.98, 7.38]), ("yönünü", [7.92]), 8.18, RY)
cap("C06", None, ("görüyorsunuz.", [8.20]), 8.88, RY)
cap("C07", ("ayrı ayrı", [15.50, 16.10]), ("değerlendiriliyor.", [16.32]), 17.06, MY)
cap("C08", ("sistem hangi", [17.16, 17.64]), ("veri ailelerinin", [18.20, 18.50]), 19.14, RY)
cap("C09", ("aynı yönde", [19.16, 19.52]), ("olduğunu", [19.84]), 20.22, RY)
cap("C10", None, ("tespit ediyor.", [20.24, 20.78]), 21.20, MY)
cap("C11", ("beklenen", [21.24]), ("zaman penceresi", [21.94, 22.36]), 23.06, RY)
cap("C12", ("ve görünümün", [23.08, 23.52]), ("bozulabileceği", [24.18]), 25.06, RY)
cap("C13", ("fiyat seviyesi", [25.08, 25.54]), ("de ekranda.", [26.00, 26.08]), 26.56, RY)
cap("C14", ("bütün bu", [27.94, 28.34]), ("verileri", [28.66]), 29.18, AY)
cap("C15", ("sizin", [29.20]), ("anlayabileceğiniz", [29.68]), 30.52, AY)
cap("C16", ("dilde", [30.54]), ("açıklıyor.", [30.88]), 31.66, AY)
cap("C17", ("hangi", [34.38]), ("teyitle", [34.78]), 35.14, AY)
cap("C18", ("ve hangi", [35.16, 35.38]), ("riskle", [35.88]), 36.22, AY)
cap("C19", ("sorularının", [36.24]), ("cevabını", [37.12]), 37.88, AY)
cap("C20", ("uygulamada", [37.90]), ("inceleyin.", [38.54]), 38.92, AY)
cap("C21", ("piyasayı", [40.06]), ("okur,", [40.52]), 41.04, AY)
cap("C22", ("verileri", [41.06]), ("analiz eder,", [41.52, 41.98]), 42.50, AY)
cap("C23", ("sinyali", [42.52]), ("üretir,", [42.96]), 43.74, AY)
cap("C24", ("nedenlerini", [43.76]), ("açıklar,", [44.32]), 45.00, AY)
cap("C25", ("son kararı", [45.16, 45.32]), ("size bırakır.", [45.66, 45.82]), 46.30, MY)

zoom = [(0, 2.66, 1.00, 1.03), (2.66, 3.78, 1.05, 1.07), (3.78, 8.90, 1.1, 1.1), (8.90, 10.94, 1.0, 1.025),
        (10.94, 14.28, 1.1, 1.1), (14.28, 17.08, 1.05, 1.07), (17.08, 20.40, 1.1, 1.1), (20.40, 21.22, 1.0, 1.02),
        (21.22, 26.60, 1.1, 1.1), (26.60, 27.92, 1.0, 1.02), (27.92, 31.68, 1.1, 1.1), (31.68, 33.68, 1.04, 1.06),
        (33.68, 34.32, 1.0, 1.01), (34.32, 38.94, 1.1, 1.1), (38.94, 40.04, 1.0, 1.02), (40.04, 45.02, 1.1, 1.1),
        (45.02, DUR, 1.04, 1.07)]
hamScale = []
for a, b, z0, z1 in zoom:
    hamScale += [[a, z0 * 50, "lin"], [b - 0.02, z1 * 50, "hold"]]

aspans = [[3.78, 8.90], [10.94, 14.28], [17.08, 20.40], [21.22, 26.60], [27.92, 31.68], [34.32, 38.94], [40.04, 45.02]]

phones3d = [
    dict(name="3D TELEFON 1 · erken uyarı listesi", scene=3, t0=1.0, a=3.78, b=5.50, x=540, y=800, s=140,
         clips=[["app_erken.mp4", 1.0]]),
    dict(name="3D TELEFON 2 · veri aileleri (Sinyal DNA)", scene=5, t0=0.3, a=10.94, b=14.28, x=540, y=690, s=112,
         clips=[["still_dna.png", 0.3]]),
    dict(name="3D TELEFON 3 · QR AI açıklıyor", scene=3, t0=1.0, a=27.92, b=31.68, x=540, y=800, s=140,
         clips=[["app_chat.mp4", 1.0]]),
    dict(name="3D TELEFON 4 · teyit / risk", scene=5, t0=0.3, a=34.32, b=38.94, x=540, y=800, s=140,
         clips=[["app_sent.mp4", 0.3], ["app_risk.mp4", 1.36, 137]]),
    dict(name="3D TELEFON 5 · okur / analiz / sinyal / neden", scene=3, t0=1.0, a=40.04, b=45.02, x=540, y=800, s=140,
         clips=[["app_home.mp4", 1.0], ["app_analiz.mp4", 2.02, 115], ["app_signal.mp4", 3.48], ["app_neden.mp4", 4.72]]),
]
centers = {3: [697, 542], 5: [445, 552]}

AX = (540, 830)
def P(fx, fy): return (220 + fx * 640, 148 + fy * 1364)
def fy_of(y_px): return (y_px - 0) / 2648.0
def zk(t, s, fx=None, fy=None, T=None):
    if fx is None: return [t, s, list(AX)]
    p = P(fx, fy)
    return [t, s, [round(T[0] - (p[0] - AX[0]) * s / 100, 1), round(T[1] - (p[1] - AX[1]) * s / 100, 1)]]
def pull(a): return [zk(a - 0.1, 300), zk(a + 0.55, 100)]

flats = [
    dict(name="AI skoru + sinyal yönü", file="still_dna.png", a=5.50, b=8.90, remap=None,
         keys=pull(5.50) + [zk(6.20, 100), zk(6.70, 175, 0.5, fy_of(766), (540, 880)), zk(8.90, 182, 0.5, fy_of(766), (540, 870))]),
    dict(name="aynı yöndeki veri aileleri", file="still_sent.png", a=17.08, b=20.40, remap=None,
         keys=pull(17.08) + [zk(18.00, 100), zk(18.50, 170, 0.5, fy_of(1356), (540, 820)), zk(19.15, 172, 0.5, fy_of(1356), (540, 815)),
                             zk(19.70, 160, 0.5, fy_of(1640), (540, 860)), zk(20.40, 164, 0.5, fy_of(1640), (540, 855))]),
    dict(name="zaman penceresi + bozulma seviyesi", file="still_dna.png", a=21.22, b=26.60, remap=None,
         keys=pull(21.22) + [zk(21.85, 100), zk(22.35, 195, 0.5, fy_of(910), (540, 860)), zk(23.55, 198, 0.5, fy_of(910), (540, 855)),
                             zk(24.15, 195, 0.31, fy_of(1724), (560, 880)), zk(26.60, 200, 0.31, fy_of(1724), (560, 875))]),
]

checklist = dict(a=8.90, out=15.40, box=[110, 1250, 970, 1880], first=70, gap=100,
                 rows=[["Teknik ve momentum", 8.94], ["Emir akışı", 10.22], ["Türev verileri", 11.04],
                       ["Likidasyon", 12.04], ["Stablecoin alım gücü", 12.88], ["Piyasa rejimi", 14.54]])

chips = dict(a=31.68, b=34.32, box=[140, 1060, 940, 1420], y=1300,
             items=[["AL", [0.25, 0.85, 0.55], 390, 32.40, 190], ["SAT", [1.0, 0.35, 0.38], 690, 32.96, 280]],
             strikeT=33.28, bigT=33.58, big="NEDEN?")

walls = [
    dict(label="HOOK", a=0.0, b=2.66, size=190, rows=[
        [250, -80, -460, True, "SİNYAL DNA • SİNYAL DNA • SİNYAL DNA"],
        [450, -520, -140, False, "ERKEN UYARI • ERKEN UYARI • ERKEN UYARI"],
        [650, -160, -540, True, "SİNYAL DNA • SİNYAL DNA • SİNYAL DNA"]]),
    dict(label="DUVAR 2", a=38.94, b=40.04, size=170, rows=[
        [260, -60, -300, True, "QUANTRADAR AI • QUANTRADAR AI • QUANTRADAR AI"],
        [450, -420, -180, False, "QUANTRADAR AI • QUANTRADAR AI • QUANTRADAR AI"],
        [640, -140, -380, True, "QUANTRADAR AI • QUANTRADAR AI • QUANTRADAR AI"]]),
]
covers = [dict(a=26.60, b=27.92, title="QR AI", size=300, y=640, sub="YAPAY ZEKA  •  SİNYAL DNA  •  SAYI 05")]
masks = [["mask_A.mp4", 0.0, 0.0, 2.66, "HOOK"], ["mask_B.mp4", 26.60, 26.60, 27.92, "KAPAK"],
         ["mask_C.mp4", 38.94, 38.94, 40.04, "DUVAR 2"]]
logos = [dict(a=2.66, b=3.78, iconY=150, iconS=44, textY=355, size=84)]
cards = [["card_dna.png", "KART · Erken Uyarı · Sinyal DNA", 0.55, 2.62, [790, 900], 48, -4],
         ["card_qrai.png", "KART · QR AI açıklaması", 29.0, 31.62, [540, 1390], 62, 0],
         ["card_post.png", "KART · Piyasayı okur, sinyali üretir, kararı sana bırakır", 45.10, 46.15, [540, 250], 78, 0]]
footers = [[5.40, 9.00], [16.98, 20.50], [21.12, 26.70]]

W, PO, MP, SP, TH = "simple_whoosh.mp3", "soft_pop.mp3", "minimal_pop.mp3", "sparkle.mp3", "thin_swoosh.mp3"
sfx = [[TH, 0.02, -18], [PO, 0.55, -13], [SP, 2.66, -17], [W, 3.70, -15], [W, 5.42, -16], [MP, 6.20, -15],
       [PO, 8.94, -12], [PO, 10.22, -12], [W, 10.86, -16], [PO, 11.04, -12], [PO, 12.04, -12], [PO, 12.88, -12],
       [PO, 14.54, -12], [TH, 16.98, -17], [MP, 18.00, -15], [TH, 21.12, -17], [MP, 21.85, -15], [MP, 23.55, -15],
       [SP, 26.60, -17], [W, 27.84, -15], [PO, 29.00, -13], [PO, 32.40, -12], [PO, 32.96, -12], [TH, 33.28, -16],
       [SP, 33.58, -17], [W, 34.24, -15], [SP, 38.94, -17], [W, 39.96, -15], [PO, 45.10, -13], [SP, 46.28, -16]]

D = dict(dur=DUR, fps=25, compName="QR5_EDIT", tag="QR5", ham=V + "/Ham.mp4", assets=A, log=V + "/ae_build_log.txt",
         aep=ROOT + "/PSD/QR5_AE.aep", phoneAep="/Users/yasaamedia/Desktop/Elyas/QuantRadaar/3-Video/PSD/Phone.aep",
         grad=[[0.42, 0.88, 1.0], [0.56, 0.38, 1.0]], navy=[0.02, 0.027, 0.075],
         violet=[0.49, 0.30, 1.0], cyan=[0.18, 0.77, 1.0], glassCol=[0.09, 0.07, 0.22],
         caps=caps, hamScale=hamScale, aspans=aspans, phones3d=phones3d, centers=centers, flats=flats,
         checklist=checklist, chips=chips, walls=walls, covers=covers, masks=masks, logos=logos, cards=cards,
         footers=footers, sfx=sfx, end=dict(fadeA=46.22, logoA=46.28),
         music=dict(file="music_house.mp3", offset=0.6, db=-19))

helpers = open(os.path.join(HERE, "..", "qr4_lib.jsx"), encoding="utf-8").read().split("    // ---------- build ----------")[0]
build = open(os.path.join(HERE, "qr5_build_part.jsx"), encoding="utf-8").read()
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "qr5_build.jsx")
with open(out, "w", encoding="utf-8-sig") as f:
    f.write("var D = " + json.dumps(D, ensure_ascii=False) + ";\n" + helpers + build)
print("captions", len(caps), "->", out)
