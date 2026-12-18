"""Klinik Acibadem / Efe Hoca implant info video: keyframe data + ExtendScript for an editable AE comp.
Usage: gen_ae.py <out.jsx>"""
import json, sys
from PIL import ImageFont

B = "/Users/yasaamedia/Desktop/Elyas/Acıbadem/Kasım/6-/"
W = json.load(open(B + "_work/words.json"))
t = lambda i: W[i]["s"]
FONT = ImageFont.truetype("/Users/yasaamedia/.reels-tools/fonts/ProximaNova-Bold.otf", 100)
DUR, FPS = 20.08, 25
GREEN = [[0.69, 0.96, 0.75], [0.04, 0.55, 0.24]]
BRAND = [0.06, 0.58, 0.25]


def width(text, size, track=-30):
    return FONT.getlength(text) * size / 100 + track / 1000 * size * (len(text) - 1)


def fit(text, size, maxw=900, track=-30):
    return round(size * min(1, maxw / width(text, size, track)))


def line(text, size, y, times=None, grad=False, maxw=900, x=540, just="c"):
    return {"text": text, "size": fit(text, size, maxw), "y": y, "times": times, "grad": grad, "x": x, "just": just}


# ---- speaker framing: anchor on the face, position clamped so the 4K frame always covers 1080x1920 ----
AX, AY = 1364, 1560


def frame(z):
    s = 0.5 * z
    px = max(1080 - (2160 - AX) * s, min(AX * s, 560))
    py = min(AY * s, max(1920 - 1940 * s, 1920 - (3840 - AY) * s, 760))  # keep the black desk front out of frame
    return [round(px, 1), round(py, 1)], round(100 * s, 2)


Z = [(0, 2.18, 1.30, 1.38), (2.18, 4.5, 1.48, 1.52), (4.5, 6.28, 1.15, 1.19), (6.28, 8.74, 1.40, 1.44),
     (8.74, 10.56, 1.22, 1.25), (10.56, 12.28, 1.26, 1.29), (12.28, 14.02, 1.42, 1.45), (14.02, 15.8, 1.20, 1.23),
     (15.8, 18.08, 1.34, 1.38), (18.08, DUR, 1.15, 1.20)]
F = 1 / FPS
ham_pos, ham_scale = [], []
for a, b, z0, z1 in Z:
    for tt, z, mode in ((a, z0, "lin"), (round(min(b, DUR) - F, 3), z1, "hold")):
        p, s = frame(z)
        ham_pos.append([tt, p, mode])
        ham_scale.append([tt, [s, s], mode])

Y = 1430
NAME, SUBNAME = "Dt. Efe Yanginer", "Klinik Acıbadem"
items = [
    {"type": "behind", "in": 0, "out": 2.4,
     "lines": [line("KLİNİK ACIBADEM  ·  BİLGİ", 34, 190), line("İMPLANT", 270, 640, grad=True, maxw=960)]},
    {"type": "border", "in": 0, "out": 2.3},
    {"type": "build", "in": 0, "out": 2.18,
     "lines": [line("implant tedavisinin", 70, 1360, [t(0), t(1)]), line("başarılı olabilmesi için", 92, 1470, [t(2), t(3), t(4)], grad=True)]},
    {"type": "nametag", "in": 0.5, "out": 4.36, "y": 1640, "name": NAME, "sub": SUBNAME,
     "w": round(max(width(NAME, 46, -10), width(SUBNAME, 32, 0)) + 150)},
    {"type": "punch", "in": 2.18, "out": 4.42, "lag": [0, t(9) - 2.18],
     "lines": [line("hastaların genel sağlığı", 70, 1330, [t(5), t(6), t(7)]), line("İYİ OLMALI", 150, 1490, grad=True)]},
    {"type": "box", "in": 4.5, "out": 6.28, "text": "tedaviye başlamadan önce", "size": 74, "y": Y, "box": BRAND, "col": [1, 1, 1]},
    {"type": "swap", "y": 1480, "words": [
        {"text": "hekiminize", "size": fit("hekiminize", 150), "in": t(17), "out": t(18), "grad": False},
        {"text": "mutlaka", "size": fit("mutlaka", 230), "in": t(18), "out": t(19), "grad": True}]},
    {"type": "icard", "in": t(19), "out": 10.45, "box": [110, 1250, 970, 1640],
     "lines": [line("genel sağlık durumunuzla", 60, 1440, [t(19), t(20), t(21)], maxw=560, x=300, just="l"),
               line("ilgili bilgi verin", 88, 1555, [t(22), t(23), t(24)], grad=True, maxw=620, x=300, just="l")]},
    {"type": "checklist", "in": t(26), "out": 15.78, "box": [90, 1170, 990, 1700],
     "header": line("ÖRNEĞİN", 40, 1265, x=170, just="l"),
     "rows": [{"t": t(27), "y": 1385, "text": "Şeker hastalığı"},
              {"t": t(31), "y": 1495, "text": "Kalp - damar rahatsızlığı"},
              {"t": t(36), "y": 1605, "text": "Kemik problemleri"}]},
    {"type": "build", "in": t(42), "out": t(47),
     "lines": [line("bunlarla ilgili bilgileri", 68, 1360, [t(42), t(43), t(44)]), line("hekiminize sunarsanız", 100, 1480, [t(45), t(46)], grad=True)]},
    {"type": "chart", "in": t(47), "out": DUR, "box": [110, 1090, 970, 1760], "chartY": 1390,
     "grow": [t(47) + 0.25, t(51) + 0.3],
     "pts": [[-340, 150], [-230, 105], [-120, 120], [-10, 35], [100, 55], [215, -55], [340, -150]],
     "label": line("BAŞARI", 38, 1200, x=180, just="l"),
     "lines": [line("tedavileriniz", 56, 1600, [t(47)]), line("çok daha başarılı", 104, 1712, [t(48), t(49), t(50)], grad=True, maxw=800)]},
]

sfx = [["thin_swoosh.mp3", 4.42, -13], ["minimal_pop.mp3", t(9), -15], ["minimal_pop.mp3", t(18), -15],
       ["thin_swoosh.mp3", t(19) - 0.08, -13], ["thin_swoosh.mp3", t(26) - 0.08, -13],
       ["soft_pop.mp3", t(27), -14], ["soft_pop.mp3", t(31), -14], ["soft_pop.mp3", t(36), -14],
       ["thin_swoosh.mp3", t(47) - 0.08, -13], ["sparkle.mp3", t(48), -15]]

D = {"dur": DUR, "fps": FPS, "ham": B + "Video/Ham.mp4", "assets": B + "AE_assets/",
     "save": B + "EfeHoca_Implant_EDIT.aep", "log": "/Users/yasaamedia/Desktop/ae_efe_log.txt", "comp": "EfeHoca_Implant_EDIT",
     "green": GREEN, "brand": BRAND, "hamPos": ham_pos, "hamScale": ham_scale, "anchor": [AX, AY],
     "items": items, "sfx": sfx, "music": {"file": "music_house.mp3", "offset": 14.0, "db": -18}}

lib = open(B + "_work/ae_efe_lib.jsx", encoding="ascii").read()
open(sys.argv[1], "w", encoding="ascii").write("var D = " + json.dumps(D, ensure_ascii=True) + ";\n" + lib)
print("ok", len(items), "items")
