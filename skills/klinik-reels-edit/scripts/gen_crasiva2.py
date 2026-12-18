#!/usr/bin/env python3
"""Crasiva 2 — hasta röportajı -> editable AE comp CRASIVA_2.
Yeni Crasiva stili: glow yazılar (koyu mavi + beyaz), L1 typing efekti + imleç,
L2 kelime kelime yandan kayarak gelir (motion blur), B-roll tam ekran değil kutu (box) olarak.
HAM önceden kesilmiş: süre = HAM süresi."""
import json, os
from PIL import ImageFont

SK = os.path.expanduser("~/.claude/skills/klinik-reels-edit/scripts")
ROOT = "/Users/yasaamedia/Desktop/Elyas/Crasiva/2-"
V = ROOT + "/VİDEO"
A = V + "/AE_assets/"
FONT = ImageFont.truetype(os.path.expanduser("~/.reels-tools/fonts/ProximaNova-Bold.otf"), 100)
DUR = 33.92
L1S, L2S, MAXW = 62, 112, 900
Y2 = 1600          # normal altyazı L2 taban çizgisi
HOOK_Y2 = 318      # hook'ta yazılar üstte (kafanın üstü)


def width(text, size):
    return FONT.getlength(text) * size / 100


def fit(text, size, maxw=MAXW):
    w = width(text, size)
    return size if w <= maxw else int(size * maxw / w)


caps = []
blk = [0]


def cap(name, l1, l2, out, hl=None, y2=Y2, s1=L1S, s2max=L2S):
    """l1 = (text, word times) typing satırı, l2 = (text, word times) kayan vurgu satırı.
    hl = L2'de koyu mavi dolgu alacak kelime aralığı [i, j)."""
    for t in (l1, l2):
        if t: assert len(t[0].split()) == len(t[1]), (name, t)
    blk[0] += 1
    side = 1 if blk[0] % 2 else -1
    s2 = fit(l2[0], s2max) if l2 else 0
    if l2:
        caps.append(dict(kind="slide", name=name + " L2 (kayarak)", text=l2[0], times=l2[1], size=s2, x=540, y=y2,
                         side=side, hl=hl, **{"in": l2[1][0] - 0.02, "out": out}))
    if l1:
        size1 = fit(l1[0], s1)
        y1 = round(y2 - 0.95 * s2) if l2 else y2
        words = l1[0].split(" ")
        # karakter bazlı typing: her kelime kendi zamanında, 0.034 s/karakter
        cs, ks, cur = 0, [], []
        x0 = 540 - width(l1[0], size1) / 2
        for k, (w, t) in enumerate(zip(words, l1[1])):
            nxt = l1[1][k + 1] if k + 1 < len(l1[1]) else out
            n = len(w) + (1 if k + 1 < len(words) else 0)
            dt = min(0.034, max(0.012, (nxt - t - 0.02) / max(n, 1)))
            for c in range(n + 1):
                tt = round(t + c * dt, 3)
                if ks and tt <= ks[-1][0]: tt = round(ks[-1][0] + 0.004, 3)
                ks.append([tt, cs + c])
                cur.append([tt, round(x0 + width(l1[0][:cs + c], size1), 1)])
            cs += n
        caps.append(dict(kind="type", name=name + " L1 (typing)", text=l1[0], size=size1, x=540, y=y1,
                         typeKeys=ks, cursor=cur, nchar=len(l1[0]), **{"in": l1[1][0] - 0.02, "out": out}))


H = dict(y2=HOOK_Y2, s1=70, s2max=120)
cap("C01", ("Ortaokuldan beri", [0.00, 0.72]), ("dişlerimden çok çektiğim", [1.02, 1.60, 1.82]), 2.40, **H)
cap("C02", ("için bütün işlemlerimi", [2.26, 2.42, 2.70]), ("burada yaptırmak istedim.", [3.30, 3.52, 3.96]), 4.48, **H)
cap("C03", ("Ve", [4.52]), ("zirkonyum", [4.68]), 5.16, hl=[0, 1])
cap("C04", ("tedavisine", [5.18]), ("başladım.", [5.74]), 6.48)
cap("C05", ("Şimdi devam eden bir", [6.52, 6.72, 7.16, 7.40]), ("implant sürecim var.", [7.56, 7.92, 8.42]), 8.70, hl=[0, 1])
cap("C06", ("Benim dişlerim yapısal olarak", [8.72, 8.90, 9.38, 9.84]), ("doktorların söylediği", [10.06, 10.64]), 11.08)
cap("C07", ("kadarıyla", [11.10]), ("kireç taşı kıvamındaymış.", [11.56, 11.94, 12.40]), 13.32, hl=[0, 2])
cap("C08", ("Yapılarında", [13.36]), ("bozukluklar varmış.", [13.86, 14.60]), 15.14)
cap("C09", ("Bu yüzden çok fazla", [15.18, 15.28, 15.54, 15.82]), ("dişçi koltuğuna oturdum.", [16.18, 16.48, 16.92]), 17.44)
cap("C10", ("Ama burada", [17.48, 17.56]), ("kalma sebebim", [17.94, 18.58]), 19.12)
cap("C11", ("gerçekten", [19.16]), ("güven veriyor olmaları.", [19.68, 20.20, 20.48]), 21.04, hl=[0, 1])
cap("C12", ("İyileşme ve tedavi", [21.08, 21.52, 21.64]), ("süreci boyunca", [22.00, 22.36]), 22.94)
cap("C13", ("hem doktorlarımızın", [22.98, 23.24]), ("empatiyle yaklaşması", [24.18, 24.70]), 25.22, hl=[0, 1])
cap("C14", ("hem de çok", [25.24, 25.42, 25.54]), ("anlayışlı", [25.68]), 26.20, hl=[0, 1])
cap("C15", ("olmalarından", [26.22]), ("kaynaklı.", [26.78]), 27.46)
cap("C16", ("Bütün süreci burada", [27.50, 27.74, 28.08]), ("devam etmeyi tercih ettim.", [28.32, 28.58, 28.86, 29.28]), 29.52)
cap("C17", ("Hayatımda ilk kez", [29.54, 30.54, 30.74]), ("dişlerimden memnun", [31.14, 31.88]), 32.20, hl=[1, 2])
cap("C18", ("bir şekilde", [32.22, 32.36]), ("aynaya baktım.", [32.66, 33.02]), 33.86)

# yavaş, yumuşak zoom (HAM 4K -> %50 = 1080)
hamScale = [[0, 50.0], [4.4, 53.0], [8.7, 50.5], [15.1, 53.0], [21.0, 50.5], [27.4, 52.5], [DUR, 51.0]]

# Kutu B-roll: file, name, a, b, src, focusY (0..1), side (+1 sağ, -1 sol)
boxes = [
    ["b_door.mp4", "KUTU kapıdan giriş (DJI 0391)", 2.62, 4.46, 0.10, 0.45, 1],
    ["b_zirk.mp4", "KUTU yakın diş / zirkonyum (DSCF6687)", 4.56, 6.46, 0.30, 0.55, -1],
    ["b_impl.mp4", "KUTU tedavi / implant (DJI 0387)", 6.62, 8.66, 0.30, 0.40, 1],
    ["b_tedA.mp4", "KUTU tedavi (DJI 0386)", 12.30, 14.96, 0.30, 0.45, -1],
    ["b_chair.mp4", "KUTU dişçi koltuğu (DJI 0389)", 15.30, 17.42, 0.30, 0.50, 1],
    ["b_doc.mp4", "KUTU doktorla konuşma (DJI 0384)", 18.50, 21.00, 0.30, 0.50, -1],
    ["b_glove.mp4", "KUTU hoca hazırlanıyor (DJI 0385)", 22.90, 25.12, 0.30, 0.45, 1],
    ["b_tedB.mp4", "KUTU tedavi (DJI 0388)", 27.56, 29.50, 0.30, 0.35, -1],
    ["b_smile.mp4", "KUTU memnun gülüş (DSCF6661)", 30.50, 33.30, 0.30, 0.40, 1],
]
BOX = dict(w=480, h=600, xr=792, xl=288, y=1076, r=34)

W_, PO, MP, SP, TH, SL = "simple_whoosh.mp3", "soft_pop.mp3", "minimal_pop.mp3", "sparkle.mp3", "thin_swoosh.mp3", "slow_swoosh.mp3"
sfx = [[TH, 0.02, -19], [SP, 1.02, -21]]
for b in boxes:
    sfx.append([W_, round(b[2] - 0.08, 2), -18])
for c in caps:
    if c["kind"] == "slide" and c.get("hl"):
        sfx.append([MP, round(c["times"][c["hl"][0]], 2), -18])
sfx.append([SP, 31.88, -20])

D = dict(dur=DUR, fps=25, compName="CRASIVA_2", ham=A + "ham_grade.mp4", assets=A, log=V + "/ae_build_log.txt",
         aep=ROOT + "/PSD/CRASIVA_2_AE.aep",
         white=[1, 1, 1], blue=[0.18, 0.42, 1.0], navy=[0.024, 0.10, 0.33], dark=[0.05, 0.19, 0.60],
         caps=caps, hamScale=hamScale, boxes=boxes, box=BOX, sfx=sfx, voiceOffset=0.02,
         music=dict(file="music_house.mp3", offset=14.0, db=-20))

helpers = open(os.path.join(SK, "qr4_lib.jsx"), encoding="utf-8").read().split("    // ---------- build ----------")[0].replace(
    "impCache[path] = it;", "try { if (it.width > 0) it.pixelAspect = 1; } catch (e) {}\n        impCache[path] = it;")
build = open(os.path.join(V, "crasiva_build_part.jsx"), encoding="utf-8").read()
out = os.path.join(V, "crasiva_build.jsx")
with open(out, "w", encoding="utf-8-sig") as f:
    f.write("var D = " + json.dumps(D, ensure_ascii=False) + ";\n" + helpers + build)
with open(os.path.join(V, "run.jsx"), "w", encoding="utf-8-sig") as f:
    f.write('try { $.evalFile(new File("%s")); } catch (e) { var f = new File("%s/ae_run_err.txt"); f.open("w"); f.write(e.toString() + " line " + e.line); f.close(); }' % (out, V))
print("captions", len(caps), "boxes", len(boxes), "->", out)
