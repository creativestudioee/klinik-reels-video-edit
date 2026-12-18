#!/usr/bin/env python3
"""Generates qr4_build.jsx: QuantRadar video 4 as an editable After Effects comp."""
import json, os, sys
from PIL import ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
V = "/Users/yasaamedia/Desktop/Elyas/QuantRadaar/4-/Video"
A = V + "/AE_assets/"
FONT = ImageFont.truetype(os.path.expanduser("~/.reels-tools/fonts/ProximaNova-Bold.otf"), 100)
DUR = 32.56
L1S, L2S = 70, 124
MAXW = 940

def fit(text, size, maxw=MAXW):
    w = FONT.getlength(text) * size / 100 * 0.97
    return size if w <= maxw else int(size * maxw / w)

caps = []
def cap(name, l1, l2, out, y2=1480, solo=None):
    """l1/l2: (text, [word times]) or None. y2 = baseline of the big line."""
    if l2:
        s2 = fit(l2[0], L2S)
        caps.append(dict(name=name + " L2", text=l2[0], times=l2[1], size=s2, x=540, y=y2,
                         grad=True, **{"in": l2[1][0] - 0.02, "out": out}))
    if l1:
        s1 = fit(l1[0], L1S)
        y1 = y2 - (0.86 * (s2 if l2 else 0)) if l2 else y2
        caps.append(dict(name=name + " L1", text=l1[0], times=l1[1], size=s1, x=540, y=round(y1),
                         grad=False, **{"in": l1[1][0] - 0.02, "out": out}))

MY, AY, RY = 1490, 1715, 1790   # baselines: man shots, under 3D phone, under flat phone
cap("C01", ("stopunu", [0.0]), ("kim patlattı?", [0.44, 0.62]), 1.40, MY)
cap("C02", None, ("stop oldum.", [1.42, 1.62]), 2.10, MY)
cap("C03", ("sonra fiyat", [2.12, 2.30]), ("geri döndü.", [2.64, 2.84]), 3.28, MY)
cap("C04", ("tanıdık", [3.30]), ("geldi mi?", [3.68, 3.92]), 4.20, MY)
cap("C05", ("o seviyede", [4.22, 4.38]), None, 4.90, AY)
cap("C06", ("hangi", [4.92]), ("likidasyonlar", [5.40]), 6.04, AY)
cap("C07", None, ("birikmişti?", [6.06]), 6.78, AY)
cap("C08", ("peki", [6.80]), ("kaldıraçlı", [7.02]), 7.62, AY)
cap("C09", ("pozisyonlar hangi", [7.64, 8.22]), ("tarafta", [8.62]), 8.94, AY)
cap("C10", None, ("yoğunlaşmıştı?", [8.96]), 9.84, AY)
cap("C12", ("birlikte", [15.90]), ("inceleyebilirsiniz.", [16.22]), 17.18, MY)
cap("C13", ("bu veriler", [17.22, 17.34]), ("geleceği", [17.76]), 18.22, RY)
cap("C14", ("garanti", [18.24]), ("etmez.", [18.58]), 19.12, RY)
cap("C15", ("riski", [19.14]), ("daha iyi", [19.60, 20.06]), 20.26, RY)
cap("C16", ("anlamanıza", [20.28]), ("yardımcı olur.", [20.82, 21.16]), 21.32, RY)
cap("C17", ("işleme girmeden", [21.38, 21.74]), ("önce", [22.16]), 22.42, MY)
cap("C18", ("sadece", [22.44]), None, 23.04, MY)
cap("C19", None, ("çizgiye değil,", [23.08, 23.64]), 23.92, 1520)
cap("C20", ("piyasanın", [23.96]), ("derinliğine", [24.44]), 25.04, RY)
cap("C21", ("de bakın.", [25.06, 25.18]), None, 25.40, RY)
cap("C22", ("piyasayı", [26.46]), ("okur,", [26.92]), 27.44, AY)
cap("C23", ("verileri", [27.50]), ("analiz eder,", [27.86, 28.28]), 28.66, AY)
cap("C24", ("sinyali", [28.74]), ("üretir,", [29.12]), 29.64, AY)
cap("C25", ("nedenlerini", [29.66]), ("açıklar,", [30.48]), 31.14, AY)
cap("C26", ("son kararı", [31.30, 31.46]), ("size bırakır.", [31.82, 32.02]), 32.30, MY)

# man-visible pieces (between jump cuts) -> slow subtle zoom; A spans get a neutral 1.10
zoom = [(0.0, 1.98, 1.00, 1.03), (1.98, 3.30, 1.06, 1.08), (3.30, 4.20, 1.00, 1.025),
        (4.20, 9.86, 1.10, 1.10), (9.86, 11.02, 1.00, 1.02), (11.02, 14.62, 1.10, 1.10),
        (14.62, 17.20, 1.05, 1.07), (17.20, 21.34, 1.10, 1.10), (21.34, 23.00, 1.00, 1.03),
        (23.00, 25.42, 1.10, 1.10), (25.42, 26.44, 1.00, 1.02), (26.44, 31.14, 1.10, 1.10),
        (31.14, DUR, 1.04, 1.07)]
hamScale = []
for a, b, z0, z1 in zoom:
    hamScale.append([a, z0 * 50, "lin"])
    hamScale.append([b - 0.02, z1 * 50, "hold"])

aspans = [[4.20, 9.86], [11.02, 14.62], [17.20, 21.34], [23.00, 25.42], [26.44, 31.14]]

phones3d = [  # scene, time offset inside template, A span, screen clips [file, placeholder start, stretch%]
    dict(name="3D TELEFON 1 · likidasyon ısı haritası", scene=3, t0=1.0, a=4.20, b=6.80, x=540, y=800, s=140,
         clips=[["app_heat.mp4", 1.0]]),
    dict(name="3D TELEFON 2 · kaldıraçlı pozisyonlar (Balina)", scene=5, t0=0.3, a=6.80, b=9.86, x=540, y=800, s=140,
         clips=[["app_balina.mp4", 0.3, 125]]),
    dict(name="3D TELEFON 3 · likidasyon + açık poz./funding", scene=3, t0=2.5, a=11.02, b=14.62, x=540, y=715, s=122,
         clips=[["app_heat2.mp4", 2.5], ["app_turev.mp4", 3.86]]),
    dict(name="3D TELEFON 4 · okur / analiz / sinyal / neden", scene=5, t0=1.2, a=26.44, b=31.14, x=540, y=800, s=140,
         clips=[["app_home.mp4", 1.2], ["app_analiz.mp4", 2.18], ["app_signal.mp4", 3.38], ["app_neden.mp4", 4.54]]),
]
centers = {3: [697, 542], 5: [445, 552]}

checklist = dict(a=11.02, out=15.85, box=[110, 1375, 970, 1845],
                 rows=[["Likidasyon bölgeleri", 11.06], ["Açık pozisyon", 12.44],
                       ["Funding oranları", 13.42], ["Emir akışları", 14.86]])

sfx = [["thin_swoosh.mp3", 0.02, -18], ["soft_pop.mp3", 1.42, -13],
       ["simple_whoosh.mp3", 4.10, -15], ["simple_whoosh.mp3", 6.70, -16], ["sparkle.mp3", 9.86, -17],
       ["simple_whoosh.mp3", 10.92, -15], ["soft_pop.mp3", 11.06, -12], ["soft_pop.mp3", 12.44, -12],
       ["soft_pop.mp3", 13.42, -12], ["soft_pop.mp3", 14.86, -12], ["thin_swoosh.mp3", 17.10, -16],
       ["minimal_pop.mp3", 19.90, -15], ["simple_whoosh.mp3", 22.92, -16], ["simple_whoosh.mp3", 23.86, -15],
       ["sparkle.mp3", 25.42, -17], ["simple_whoosh.mp3", 26.36, -15], ["soft_pop.mp3", 31.30, -13],
       ["sparkle.mp3", 32.02, -16]]

D = dict(dur=DUR, fps=25, ham=V + "/Ham.mp4", assets=A, log=V + "/ae_build_log.txt",
         grad=[[0.42, 0.88, 1.0], [0.56, 0.38, 1.0]], navy=[0.02, 0.027, 0.075],
         violet=[0.49, 0.30, 1.0], cyan=[0.18, 0.77, 1.0], glassCol=[0.09, 0.07, 0.22],
         caps=caps, hamScale=hamScale, aspans=aspans, phones3d=phones3d, centers=centers,
         checklist=checklist, sfx=sfx, music=dict(file="music_house.mp3", offset=14.0, db=-19))

lib = open(os.path.join(HERE, "qr4_lib.jsx"), encoding="utf-8").read()
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "qr4_build.jsx")
with open(out, "w", encoding="utf-8-sig") as f:
    f.write("var D = " + json.dumps(D, ensure_ascii=False) + ";\n" + lib)
print("captions", len(caps), "->", out)
