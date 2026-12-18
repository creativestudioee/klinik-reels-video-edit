#!/usr/bin/env python3
"""QuantRadar video 8 (Bildirimler) -> editable AE comp QR8_EDIT."""
import json, os, sys
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = "/Users/yasaamedia/Desktop/Elyas/QuantRadaar/8-"
V = ROOT + "/Video"
A = V + "/AE_assets/"
FONT = ImageFont.truetype(os.path.expanduser("~/.reels-tools/fonts/ProximaNova-Bold.otf"), 100)
DUR = 34.60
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
cap("C01", ("sen uyurken", [0.0, 0.4]), ("piyasa uyumuyor.", [0.96, 1.44]), 1.92, MY)
cap("C02", ("ben biraz", [2.08, 2.28]), ("uyuyayım,", [2.58]), 3.10, MY)
cap("C03", ("piyasa biraz", [3.12, 3.36]), ("beklesin.", [3.60]), 4.18, MY)
cap("C04", None, ("beklemez arkadaşlar.", [4.30, 4.82]), 5.50, MY)
cap("C05", ("kripto piyasası", [5.72, 6.02]), ("günün her saati", [6.48, 6.96, 7.24]), 7.58, MY)
cap("C06", None, ("hareket ediyor.", [7.60, 7.92]), 8.24, MY)
cap("C07", ("binlerce coin", [8.44, 9.04]), ("arasındaki", [9.26]), 9.82, AY)
cap("C08", ("değişimleri", [9.84]), ("tek tek", [10.56, 11.00]), 11.16, AY)
cap("C09", ("takip etmek", [11.18, 11.64]), ("kolay değil.", [11.94, 12.40]), 12.78, AY)
cap("C11", ("bildirim olarak", [19.10, 19.48]), ("size gösterir.", [19.74, 19.96]), 20.58, MY)
cap("C12", ("bildirime", [20.64]), ("dokunur,", [21.06]), 21.68, RY)
cap("C13", ("analiz ve", [21.70, 22.08]), ("gerekçeyi incelersin.", [22.24, 22.84]), 23.40, RY)
cap("C14", ("siz hayatınıza", [23.50, 23.86]), ("devam edin,", [24.50, 24.78]), 25.14, MY)
cap("C15", ("piyasa takibini", [25.26, 25.52]), ("verilerle kolaylaştırın.", [26.12, 26.74]), 27.40, AY)
cap("C16", ("piyasayı", [28.50]), ("okur,", [28.94]), 29.46, AY)
cap("C17", ("verileri", [29.48]), ("analiz eder,", [29.86, 30.26]), 30.66, AY)
cap("C18", ("sinyali", [30.68]), ("üretir,", [31.04]), 31.88, AY)
cap("C19", ("nedenlerini", [31.90]), ("açıklar,", [32.36]), 32.94, AY)
cap("C20", ("son kararı", [33.06, 33.24]), ("size bırakır.", [33.60, 33.76]), 34.00, MY)

zoom = [(0, 1.94, 1.00, 1.03), (1.94, 4.20, 1.05, 1.08), (4.20, 12.80, 1.1, 1.1), (12.80, 13.82, 1.0, 1.02),
        (13.82, 19.10, 1.1, 1.1), (19.10, 20.60, 1.0, 1.03), (20.60, 23.42, 1.1, 1.1), (23.42, 25.16, 1.04, 1.06),
        (25.16, 27.46, 1.1, 1.1), (27.46, 28.48, 1.0, 1.02), (28.48, 32.96, 1.1, 1.1), (32.96, DUR, 1.03, 1.06)]
hamScale = []
for a, b, z0, z1 in zoom:
    hamScale += [[a, z0 * 50, "lin"], [b - 0.02, z1 * 50, "hold"]]

aspans = [[4.20, 12.80], [13.82, 19.10], [20.60, 23.42], [25.16, 27.46], [28.48, 32.96]]
phones3d = [
    dict(name="3D TELEFON 1 · Radar (binlerce coin)", scene=3, t0=1.0, a=8.26, b=12.80, x=540, y=800, s=140,
         clips=[["app_radar.mp4", 1.0]]),
    dict(name="3D TELEFON 2 · Bildirimler: erken uyarı / alış-satış / likidasyon", scene=5, t0=0.3, a=13.82, b=19.10, x=540, y=690, s=112,
         clips=[["app_erken2.mp4", 0.3, 150], ["still_sinyal.png", 2.10], ["still_likid.png", 3.72]]),
    dict(name="3D TELEFON 3 · verilerle takip", scene=5, t0=0.3, a=25.16, b=27.46, x=540, y=800, s=140,
         clips=[["app_home.mp4", 0.3, 115]]),
    dict(name="3D TELEFON 4 · okur / analiz / sinyal / neden", scene=3, t0=1.0, a=28.48, b=32.96, x=540, y=800, s=140,
         clips=[["app_home.mp4", 1.0], ["app_analiz.mp4", 2.0], ["app_signal.mp4", 3.2], ["app_neden.mp4", 4.42]]),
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
    dict(name="bildirime dokun (likidasyon)", file="still_likid.png", a=20.60, b=21.66, remap=None,
         keys=pull(20.60)[:1] + [zk(20.95, 150, 0.5, fy_of(505), (540, 700)), zk(21.66, 154, 0.5, fy_of(505), (540, 700))]),
    dict(name="analiz ve gerekçe (QR AI)", file="still_dna.png", a=21.66, b=23.42, remap=None,
         keys=[zk(21.56, 220), zk(21.95, 100), zk(22.20, 100), zk(22.65, 172, 0.5, fy_of(1965), (540, 880)), zk(23.42, 176, 0.5, fy_of(1965), (540, 875))]),
]
taps = [dict(t=21.06, pos=[540, 700])]
checklist = dict(a=13.82, out=18.95, box=[110, 1250, 970, 1580], first=72, gap=100,
                 rows=[["Erken uyarı sinyalleri", 13.84], ["Alış-satış yönleri", 15.62], ["Likidasyon gelişmeleri", 17.68]])
chips = None
charts = [dict(a=4.20, b=8.26, draw=2.0, color=None, pts=[[60, 900], [80, 820], [160, 980], [250, 760], [330, 1000], [420, 700],
               [500, 940], [590, 640], [680, 900], [770, 600], [860, 820], [950, 560], [1040, 740], [1140, 520]])]
pills = [dict(text="Zzz…", color=[0.56, 0.38, 1.0], pos=[800, 330], w=250, rot=6, a=2.50, b=4.15),
         dict(text="7/24", color=[0.18, 0.77, 1.0], pos=[300, 470], w=230, rot=-4, a=6.96, b=8.20),
         dict(text="1436 coin", color=[0.18, 0.77, 1.0], pos=[790, 300], w=360, rot=4, a=8.44, b=12.70)]
cta = None
walls = [dict(label="HOOK", a=0.0, b=1.94, size=180, rows=[
        [250, -60, -330, True, "PİYASA UYUMUYOR • PİYASA UYUMUYOR • PİYASA UYUMUYOR"],
        [450, -460, -190, False, "SEN UYURKEN • SEN UYURKEN • SEN UYURKEN"],
        [650, -120, -390, True, "PİYASA UYUMUYOR • PİYASA UYUMUYOR • PİYASA UYUMUYOR"]])]
covers = [dict(a=27.46, b=28.48, title="QUANTRADAR", size=140, y=620, sub="AI  •  ERKEN UYARI  •  BİLDİRİMLER")]
masks = [["mask_A.mp4", 0.0, 0.0, 1.94, "HOOK"], ["mask_B.mp4", 27.42, 27.46, 28.48, "KAPAK"]]
logos = [dict(a=12.80, b=13.82, iconY=165, iconS=42, textY=375, size=82)]
cards = [["card_notif.png", "KART · push bildirimi (likidasyon dalgası)", 19.04, 20.58, [540, 250], 80, 0],
         ["card_post.png", "KART · Piyasayı okur, sinyali üretir, kararı sana bırakır", 33.0, 33.95, [540, 250], 78, 0]]
footers = [[20.50, 23.52]]

W, PO, MP, SP, TH = "simple_whoosh.mp3", "soft_pop.mp3", "minimal_pop.mp3", "sparkle.mp3", "thin_swoosh.mp3"
sfx = [[TH, 0.02, -18], [PO, 2.50, -13], [W, 4.12, -15], [PO, 6.96, -12], [W, 8.18, -15], [PO, 8.44, -12],
       [SP, 12.80, -17], [W, 13.74, -15], [PO, 13.84, -12], [PO, 15.62, -12], [PO, 17.68, -12], [PO, 19.04, -10],
       [W, 20.52, -16], [MP, 21.06, -12], [MP, 22.20, -15], [W, 25.08, -15], [SP, 27.46, -17], [W, 28.40, -15],
       [PO, 33.00, -13], [SP, 34.00, -16]]

D = dict(dur=DUR, fps=25, compName="QR8_EDIT", tag="QR8", ham=V + "/Ham.mp4", assets=A, log=V + "/ae_build_log.txt",
         aep=ROOT + "/psd/QR8_AE.aep", phoneAep="/Users/yasaamedia/Desktop/Elyas/QuantRadaar/3-Video/PSD/Phone.aep",
         grad=[[0.42, 0.88, 1.0], [0.56, 0.38, 1.0]], navy=[0.02, 0.027, 0.075],
         violet=[0.49, 0.30, 1.0], cyan=[0.18, 0.77, 1.0], glassCol=[0.09, 0.07, 0.22],
         caps=caps, hamScale=hamScale, aspans=aspans, phones3d=phones3d, centers=centers, flats=flats, taps=taps,
         checklist=checklist, chips=chips, charts=charts, pills=pills, cta=cta, walls=walls, covers=covers, masks=masks,
         logos=logos, cards=cards, footers=footers, sfx=sfx, end=dict(fadeA=33.95, logoA=34.00),
         music=dict(file="music_house.mp3", offset=12.0, db=-19))

helpers = open(os.path.join(HERE, "..", "qr4_lib.jsx"), encoding="utf-8").read().split("    // ---------- build ----------")[0]
build = open(os.path.join(HERE, "qr8_build_part.jsx"), encoding="utf-8").read()
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "qr8_build.jsx")
with open(out, "w", encoding="utf-8-sig") as f:
    f.write("var D = " + json.dumps(D, ensure_ascii=False) + ";\n" + helpers + build)
print("captions", len(caps), "->", out)
