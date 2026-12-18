#!/usr/bin/env python3
"""Crasiva 3 — hasta röportajı (Türkçe konuşma, İngilizce altyazı) -> editable AE comp CRASIVA_3.
Yeni Crasiva stili: glow yazılar (koyu mavi + beyaz), L1 typing efekti + imleç,
L2 kelime kelime yandan kayarak gelir (motion blur), B-roll tam ekran değil kutu (box) olarak.
HAM önceden kesilmiş: süre = HAM süresi."""
import json, os
from PIL import ImageFont

SK = os.path.expanduser("~/.claude/skills/klinik-reels-edit/scripts")
ROOT = "/Users/yasaamedia/Desktop/Elyas/Crasiva/3-"
V = ROOT + "/Video"
A = V + "/AE_assets/"
FONT = ImageFont.truetype(os.path.expanduser("~/.reels-tools/fonts/ProximaNova-Bold.otf"), 100)
DUR = 22.52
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


def en(text, a, b):
    """İngilizce kelimelere zaman: Türkçe konuşma aralığına [a, b] karakter uzunluğuna göre dağıt."""
    ws = text.split(" "); tot = sum(len(w) + 1 for w in ws); t, out = a, []
    for w in ws:
        out.append(round(t, 2)); t += (b - a) * (len(w) + 1) / tot
    return (text, out)


H = dict(s1=70, s2max=120)  # lamba yüzünden hook da altta (siyah kıyafet üstünde), büyük
# Türkçe konuşma -> İngilizce altyazı (anlam korunarak)
cap("C01", en("At first it was", 0.00, 0.62), en("a little hard,", 0.68, 1.30), 1.44, **H)
cap("C02", en("but I", 1.44, 1.70), en("got through it.", 1.76, 2.50), 2.72, **H)
cap("C03", en("I came to the clinic", 2.74, 3.30), en("for implant treatment.", 3.36, 4.50), 5.10, hl=[1, 2], **H)
cap("C04", en("I was truly", 5.14, 5.56), en("very comfortable.", 5.62, 6.10), 6.64, hl=[1, 2])
cap("C05", en("The implant treatment", 6.68, 7.40), en("was comfortable,", 7.52, 8.20), 8.50)
cap("C06", en("smooth and", 8.52, 8.96), en("painless.", 9.04, 9.30), 10.04, hl=[0, 1])
cap("C07", en("I recommend it", 10.08, 10.70), en("to everyone,", 10.84, 11.40), 11.60)
cap("C08", en("so many people ask me:", 11.62, 12.80), en("how did it go?", 12.96, 13.60), 13.84)
cap("C09", en("are you", 13.86, 14.06), en("happy?", 14.16, 14.40), 14.62, hl=[0, 1])
cap("C10", en("God bless", 14.64, 15.10), en("our doctors.", 15.40, 15.90), 16.42)
cap("C11", en("They're all so kind,", 16.44, 17.30), en("the staff too.", 17.56, 18.20), 18.68)
cap("C12", en("They welcome you", 18.70, 19.10), en("so warmly.", 19.28, 19.70), 20.16, hl=[1, 2])
cap("C13", en("I recommend this place", 20.18, 21.40), en("to everyone.", 21.56, 21.95), 22.46)

# yavaş, yumuşak zoom (HAM 4K -> %50 = 1080)
hamScale = [[0, 50.0], [5.0, 53.0], [10.0, 50.5], [14.6, 53.0], [18.7, 50.8], [DUR, 52.5]]

# Kutu B-roll: file, name, a, b, src, focusY (0..1), side (+1 sağ, -1 sol)
boxes = [
    ["b_door.mp4", "KUTU kapıdan giriş (DJI 0408)", 2.90, 4.92, 0.30, 0.50, 1],
    ["b_smileA.mp4", "KUTU yakın diş (DSCF6824)", 5.10, 6.62, 0.30, 0.55, -1],
    ["b_impl.mp4", "KUTU implant tedavisi (DJI 0405)", 6.80, 8.50, 0.30, 0.45, 1],
    ["b_smileB.mp4", "KUTU yakın diş (DSCF6873)", 8.66, 10.02, 0.30, 0.55, -1],
    ["b_treat.mp4", "KUTU tedavi (DJI 0403)", 11.70, 13.84, 0.30, 0.45, 1],
    ["b_doc.mp4", "KUTU doktorla konuşma (DJI 0401)", 14.66, 16.40, 0.30, 0.50, -1],
    ["b_staff.mp4", "KUTU resepsiyon / çalışanlar (DJI 0409)", 16.56, 18.62, 0.30, 0.55, 1],
    ["b_thumb.mp4", "KUTU yakın diş + başparmak (DSCF6824)", 20.24, 22.30, 0.30, 0.50, -1],
]
BOX = dict(w=480, h=600, xr=792, xl=288, y=1076, r=34)

W_, PO, MP, SP, TH, SL = "simple_whoosh.mp3", "soft_pop.mp3", "minimal_pop.mp3", "sparkle.mp3", "thin_swoosh.mp3", "slow_swoosh.mp3"
sfx = [[TH, 0.02, -19], [SP, 1.02, -21]]
for b in boxes:
    sfx.append([W_, round(b[2] - 0.08, 2), -18])
for c in caps:
    if c["kind"] == "slide" and c.get("hl"):
        sfx.append([MP, round(c["times"][c["hl"][0]], 2), -18])
sfx.append([SP, 21.56, -20])

D = dict(dur=DUR, fps=25, compName="CRASIVA_3", ham=A + "ham_grade.mp4", assets=A, log=V + "/ae_build_log.txt",
         aep=ROOT + "/PSD/CRASIVA_3_AE.aep",
         white=[1, 1, 1], blue=[0.18, 0.42, 1.0], navy=[0.024, 0.10, 0.33], dark=[0.05, 0.19, 0.60],
         caps=caps, hamScale=hamScale, boxes=boxes, box=BOX, sfx=sfx, voiceOffset=0.0,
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
