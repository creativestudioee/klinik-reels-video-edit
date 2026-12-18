#!/usr/bin/env python3
"""QuantRadar video 7 (Balinalar / para akışı) -> editable AE comp QR7_EDIT."""
import json, os, sys
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "/Users/yasaamedia/Desktop/Elyas/QuantRadaar/7-"
V = ROOT + "/Video"
A = V + "/AE_assets/"
FONT = ImageFont.truetype(os.path.expanduser("~/.reels-tools/fonts/ProximaNova-Bold.otf"), 100)
DUR = 28.30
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
cap("C01", ("sen alırken", [0.0, 0.4]), ("kim satıyor?", [0.78, 1.0]), 1.50, MY)
cap("C02", ("bir coin", [1.54, 1.68]), ("yükseliyor.", [1.94]), 2.66, MY)
cap("C03", ("herkes", [2.68]), ("heyecanlı.", [3.02]), 3.70, MY)
cap("C04", ("iyi de sen", [3.72, 3.92, 4.12]), ("alırken", [4.64]), 5.08, MY)
cap("C05", ("kim satıyor", [5.10, 5.38]), ("arkadaş?", [5.74]), 6.18, MY)
cap("C06", ("balinalar", [6.24]), ("ne yapıyor?", [6.72, 6.84]), 7.30, AY)
cap("C07", ("büyük işlemler", [7.32, 7.64]), ("hangi yönde?", [8.10, 8.48]), 8.80, AY)
cap("C08", ("alım baskısı", [8.82, 9.08]), ("mı var?", [9.50, 9.62]), 10.02, RY)
cap("C09", ("ya da satış", [10.04, 10.18, 10.30]), ("baskısı mı?", [10.62, 11.06]), 11.36, RY)
cap("C10", ("ile balina takibi,", [12.18, 12.42, 12.84]), None, 13.42, MY)
cap("C11", ("tek bir yerden", [17.02, 17.36, 17.50]), ("inceleyebilirsin.", [17.78]), 18.52, MY)
cap("C12", ("çünkü piyasada", [18.60, 18.90]), ("sadece fiyat", [19.50, 19.92]), 20.24, MY)
cap("C13", None, ("hareket etmez.", [20.26, 20.56]), 21.02, MY)
cap("C14", ("para da", [21.04, 21.24]), ("hareket eder.", [21.34, 21.68]), 22.06, RY)
cap("C15", ("tam olarak bunun için", [23.16, 23.44, 23.70, 23.90]), ("geliştirildi.", [24.08]), 24.52, MY)
cap("C16", ("verileri gör,", [24.56, 24.92]), ("kararını kendin ver.", [25.34, 25.76, 26.08]), 26.34, AY)
cap("C17", ("QuantRadar AI", [26.38, 26.46]), ("3 gün ücretsiz", [26.42, 26.56, 26.70]), 28.00, 1440)

zoom = [(0, 1.52, 1.00, 1.03), (1.52, 3.72, 1.1, 1.1), (3.72, 5.20, 1.0, 1.03), (5.20, 6.20, 1.06, 1.08),
        (6.20, 11.38, 1.1, 1.1), (11.38, 13.44, 1.0, 1.02), (13.44, 22.10, 1.1, 1.1), (22.10, 24.54, 1.0, 1.03),
        (24.54, 26.36, 1.1, 1.1), (26.36, DUR, 1.0, 1.04)]
hamScale = []
for a, b, z0, z1 in zoom:
    hamScale += [[a, z0 * 50, "lin"], [b - 0.02, z1 * 50, "hold"]]

aspans = [[1.52, 3.72], [6.20, 11.38], [13.44, 22.10], [24.54, 26.36]]
phones3d = [
    dict(name="3D TELEFON 1 · Balina Takibi / Büyük İşlemler", scene=5, t0=0.3, a=6.20, b=8.80, x=540, y=800, s=140,
         clips=[["app_genel.mp4", 0.3], ["app_buyuk.mp4", 1.42]]),
    dict(name="3D TELEFON 2 · büyük işlem / para akışı / veriler / menü", scene=3, t0=1.0, a=13.44, b=18.54, x=540, y=690, s=112,
         clips=[["app_buyuk.mp4", 1.0], ["app_paraakisi.mp4", 2.02], ["app_turev.mp4", 3.48], ["app_menu.mp4", 4.56]]),
    dict(name="3D TELEFON 3 · verileri gör", scene=5, t0=0.3, a=24.54, b=26.36, x=540, y=800, s=140,
         clips=[["app_home.mp4", 0.3]]),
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
    dict(name="alım / satış baskısı (Para Akışı)", file="still_para.png", a=8.80, b=11.38, remap=None,
         keys=pull(8.80) + [zk(9.30, 100), zk(9.75, 250, 0.30, fy_of(700), (540, 860)), zk(10.25, 252, 0.30, fy_of(700), (540, 858)),
                            zk(10.75, 250, 0.72, fy_of(700), (540, 860)), zk(11.38, 254, 0.72, fy_of(700), (540, 856))]),
    dict(name="para da hareket eder", file="app_paraakisi.mp4", a=21.04, b=22.10, remap=None,
         keys=pull(21.04) + [zk(22.10, 104)]),
]
checklist = dict(a=13.44, out=16.95, box=[110, 1250, 970, 1680], first=72, gap=100,
                 rows=[["Balina takibi", 13.46], ["Büyük işlemler", 13.60], ["Para akışı", 14.50], ["Piyasa verileri", 16.02]])
chips = None
charts = [dict(a=1.52, b=3.72, draw=1.2, color=None, pts=[[-60, 1150], [100, 1080], [200, 1120], [300, 960], [400, 1010], [500, 850],
               [600, 900], [700, 700], [800, 740], [900, 540], [1000, 500], [1140, 420]]),
          dict(a=18.54, b=21.04, draw=1.4, color=None, pts=[[-60, 900], [100, 860], [200, 940], [300, 880], [400, 960], [500, 900],
               [600, 980], [700, 920], [800, 1000], [900, 940], [1000, 980], [1140, 960]])]
pills = [dict(text="+%8,4", color=[0.25, 0.85, 0.55], pos=[780, 390], w=300, rot=-4, a=1.94, b=3.66),
         dict(text="Fiyat", color=[0.18, 0.77, 1.0], pos=[780, 820], w=270, rot=3, a=19.92, b=20.98)]
cta = dict(a=26.36, b=28.05, box=[110, 1180, 970, 1720], btnY=1610, btnT=27.18, btnText="Hemen dene")
walls = [dict(label="HOOK", a=0.0, b=1.52, size=180, rows=[
        [250, -60, -300, True, "KİM SATIYOR? • KİM SATIYOR? • KİM SATIYOR?"],
        [450, -460, -220, False, "SEN ALIRKEN • SEN ALIRKEN • SEN ALIRKEN"],
        [650, -120, -360, True, "KİM SATIYOR? • KİM SATIYOR? • KİM SATIYOR?"]])]
covers = [dict(a=22.10, b=24.54, title="QUANTRADAR", size=140, y=620, sub="AI  •  BALİNA TAKİBİ  •  PARA AKIŞI")]
masks = [["mask_A.mp4", 0.0, 0.0, 1.52, "HOOK"], ["mask_B.mp4", 22.06, 22.10, 24.54, "KAPAK"]]
logos = [dict(a=11.38, b=13.44, iconY=140, iconS=40, textY=335, size=80),
         dict(a=26.36, b=28.0, iconY=215, iconS=46, textY=0, size=0, noText=True)]
cards = []
footers = [[8.70, 11.48], [20.94, 22.20]]

W, PO, MP, SP, TH = "simple_whoosh.mp3", "soft_pop.mp3", "minimal_pop.mp3", "sparkle.mp3", "thin_swoosh.mp3"
sfx = [[TH, 0.02, -18], [W, 1.44, -15], [PO, 1.94, -12], [W, 6.12, -15], [W, 8.72, -16], [MP, 9.30, -15], [MP, 10.25, -16],
       [SP, 11.38, -17], [W, 13.36, -15], [PO, 13.46, -12], [PO, 13.60, -13], [PO, 14.50, -12], [PO, 16.02, -12],
       [TH, 18.48, -17], [PO, 19.92, -12], [W, 20.96, -16], [SP, 22.10, -17], [W, 24.46, -15], [SP, 26.36, -17],
       [PO, 27.18, -12], [SP, 27.90, -16]]

D = dict(dur=DUR, fps=25, compName="QR7_EDIT", tag="QR7", ham=V + "/Ham.mp4", assets=A, log=V + "/ae_build_log.txt",
         aep=ROOT + "/PSD/QR7_AE.aep", phoneAep="/Users/yasaamedia/Desktop/Elyas/QuantRadaar/3-Video/PSD/Phone.aep",
         grad=[[0.42, 0.88, 1.0], [0.56, 0.38, 1.0]], navy=[0.02, 0.027, 0.075],
         violet=[0.49, 0.30, 1.0], cyan=[0.18, 0.77, 1.0], glassCol=[0.09, 0.07, 0.22],
         caps=caps, hamScale=hamScale, aspans=aspans, phones3d=phones3d, centers=centers, flats=flats,
         checklist=checklist, chips=chips, charts=charts, pills=pills, cta=cta, walls=walls, covers=covers, masks=masks,
         logos=logos, cards=cards, footers=footers, sfx=sfx, end=dict(fadeA=27.85, logoA=27.90),
         music=dict(file="music_house.mp3", offset=14.0, db=-19))

helpers = open(os.path.join(HERE, "..", "qr4_lib.jsx"), encoding="utf-8").read().split("    // ---------- build ----------")[0]
build = open(os.path.join(HERE, "qr7_build_part.jsx"), encoding="utf-8").read()
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "qr7_build.jsx")
with open(out, "w", encoding="utf-8-sig") as f:
    f.write("var D = " + json.dumps(D, ensure_ascii=False) + ";\n" + helpers + build)
print("captions", len(caps), "->", out)
