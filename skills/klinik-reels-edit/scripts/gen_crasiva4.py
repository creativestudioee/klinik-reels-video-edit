#!/usr/bin/env python3
"""Crasiva 4 — hasta röportajı (ara sahneler TAM EKRAN, yumuşak blur-crossfade; kutu yok; verilen müzikli ses) (Türkçe konuşma, İngilizce altyazı) -> editable AE comp CRASIVA_3.
Yeni Crasiva stili: glow yazılar (koyu mavi + beyaz), L1 typing efekti + imleç,
L2 kelime kelime yandan kayarak gelir (motion blur), B-roll tam ekran değil kutu (box) olarak.
HAM önceden kesilmiş: süre = HAM süresi."""
import json, os
from PIL import ImageFont

SK = os.path.expanduser("~/.claude/skills/klinik-reels-edit/scripts")
ROOT = "/Users/yasaamedia/Desktop/Elyas/Crasiva/4-"
V = ROOT + "/Video"
A = V + "/AE_assets/"
FONT = ImageFont.truetype(os.path.expanduser("~/.reels-tools/fonts/ProximaNova-Bold.otf"), 100)
DUR = 19.96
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


H = dict(y2=HOOK_Y2, s1=70, s2max=120)
# Türkçe konuşma -> İngilizce altyazı (anlam korunarak)
cap("C01", en("Due to my age,", 0.00, 0.80), en("over time,", 0.84, 1.60), 2.02, **H)
cap("C02", en("my teeth had", 2.04, 2.60), en("decayed,", 2.64, 3.00), 3.48, hl=[0, 1], **H)
cap("C03", en("so we needed to start", 3.50, 4.60), en("an intensive treatment.", 4.68, 5.84), 6.50, hl=[1, 2], **H)
cap("C04", en("And so we started", 6.56, 7.30), en("the treatment process.", 7.32, 7.90), 8.06)
cap("C05", en("The treatment", 8.10, 8.90), en("went on very comfortably.", 8.98, 10.48), 10.96, hl=[3, 4])
cap("C06", en("With their warm smiles,", 11.02, 11.90), en("so friendly and sincere,", 11.98, 13.10), 13.12, hl=[1, 2])
cap("C07", en("they're the kind of people", 13.14, 14.70), en("who keep you coming back.", 14.78, 16.30), 16.36)
cap("C08", en("Right now I'm", 16.38, 16.80), en("very happy.", 16.82, 17.30), 17.58, hl=[1, 2])
cap("C09", en("We're still continuing", 17.60, 18.40), en("the treatment right now.", 18.50, 19.60), 19.92)

# yavaş, yumuşak zoom (HAM 4K -> %50 = 1080)
hamScale = [[0, 50.0], [6.5, 53.0], [11.0, 50.5], [16.4, 53.0], [DUR, 51.5]]

# Kutu B-roll: file, name, a, b, src, focusY (0..1), side (+1 sağ, -1 sol)
boxes = [
    ["b_door.mp4", "KUTU kapıdan giriş (DJI 0410)", 1.60, 3.40, 0.30, 0.50, 1],
    ["b_doc.mp4", "KUTU tedavi / hekim (DSCF6880)", 3.60, 6.44, 0.30, 0.42, -1],
    ["b_xray.mp4", "KUTU röntgen (DSCF6932)", 6.60, 8.00, 0.30, 0.45, 1],
    ["b_smile.mp4", "KUTU yakın diş (DSCF6936)", 8.40, 10.90, 0.30, 0.55, -1],
    ["b_welcome.mp4", "KUTU resepsiyonda karşılama (DJI 0411)", 11.10, 13.30, 0.30, 0.55, 1],
    ["b_lounge.mp4", "KUTU bekleme alanı (DSCF6920)", 13.60, 16.20, 0.30, 0.55, -1],
    ["b_thumb.mp4", "KUTU başparmak (DSCF6935)", 16.40, 18.30, 0.30, 0.45, 1],
]
BOX = dict(w=480, h=600, xr=792, xl=288, y=1076, r=34)

W_, PO, MP, SP, TH, SL = "simple_whoosh.mp3", "soft_pop.mp3", "minimal_pop.mp3", "sparkle.mp3", "thin_swoosh.mp3", "slow_swoosh.mp3"
sfx = [[TH, 0.02, -19], [SP, 1.02, -21]]
for b in boxes:
    sfx.append([SL, round(b[2] - 0.05, 2), -24])  # yumuşak, çok kısık
for c in caps:
    if c["kind"] == "slide" and c.get("hl"):
        sfx.append([MP, round(c["times"][c["hl"][0]], 2), -18])
sfx.append([SP, 16.82, -22])

D = dict(dur=DUR, fps=25, compName="CRASIVA_4", ham=A + "ham_grade.mp4", assets=A, log=V + "/ae_build_log.txt",
         aep=ROOT + "/PSD/CRASIVA_4_AE.aep",
         white=[1, 1, 1], blue=[0.18, 0.42, 1.0], navy=[0.024, 0.10, 0.33], dark=[0.05, 0.19, 0.60],
         caps=caps, hamScale=hamScale, boxes=boxes, box=BOX, sfx=sfx, voiceOffset=0.02, voiceFile="ses_muzikli.wav", voiceName="SES (verilen ses, müzik içinde)", altVoice="voice_ham.wav",
         music=None)

helpers = open(os.path.join(SK, "qr4_lib.jsx"), encoding="utf-8").read().split("    // ---------- build ----------")[0].replace(
    "impCache[path] = it;", "try { if (it.width > 0) it.pixelAspect = 1; } catch (e) {}\n        impCache[path] = it;")
build = open(os.path.join(V, "crasiva_build_part.jsx"), encoding="utf-8").read()
out = os.path.join(V, "crasiva_build.jsx")
with open(out, "w", encoding="utf-8-sig") as f:
    f.write("var D = " + json.dumps(D, ensure_ascii=False) + ";\n" + helpers + build)
with open(os.path.join(V, "run.jsx"), "w", encoding="utf-8-sig") as f:
    f.write('try { $.evalFile(new File("%s")); } catch (e) { var f = new File("%s/ae_run_err.txt"); f.open("w"); f.write(e.toString() + " line " + e.line); f.close(); }' % (out, V))
print("captions", len(caps), "boxes", len(boxes), "->", out)
