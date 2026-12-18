#!/usr/bin/env python3
"""Crasiva 6 (kıvırcık saçlı hasta, 2. video) — statik, ara sahneler TAM EKRAN yumuşak blur-crossfade, kutu/pop yok.
Crasiva 4 — hasta röportajı (ara sahneler TAM EKRAN, yumuşak blur-crossfade; kutu yok; verilen müzikli ses) (Türkçe konuşma, İngilizce altyazı) -> editable AE comp CRASIVA_3.
Yeni Crasiva stili: glow yazılar (koyu mavi + beyaz), L1 typing efekti + imleç,
L2 kelime kelime yandan kayarak gelir (motion blur), B-roll tam ekran değil kutu (box) olarak.
HAM önceden kesilmiş: süre = HAM süresi."""
import json, os
from PIL import ImageFont

SK = os.path.expanduser("~/.claude/skills/klinik-reels-edit/scripts")
ROOT = "/Users/yasaamedia/Desktop/Elyas/Crasiva/6-"
V = ROOT + "/Video"
A = V + "/AE_assets/"
FONT = ImageFont.truetype(os.path.expanduser("~/.reels-tools/fonts/ProximaNova-Bold.otf"), 100)
DUR = 21.08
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
# Türkçe konuşma (Ses_podcast) -> İngilizce altyazı (anlam korunarak)
cap("C01", en("They all treated me", 0.00, 1.40), en("as if treating themselves,", 1.46, 2.70), 2.76, **H)
cap("C02", en("and so gently that", 2.78, 3.40), en("with none of them", 3.42, 4.30), 4.34, **H)
cap("C03", en("did I ever have", 4.36, 5.00), en("any problems.", 5.06, 5.80), 6.10, hl=[1, 2])
cap("C04", en("It felt like coming", 6.16, 7.10), en("somewhere familiar.", 7.18, 8.10), 8.48, hl=[1, 2])
cap("C05", en("That's why I've always", 8.54, 9.90), en("chosen this place.", 10.06, 10.94), 11.12, hl=[0, 1])
cap("C06", en("I went through", 11.16, 11.90), en("a very long process.", 11.96, 13.20), 13.50, hl=[2, 3])
cap("C07", en("I've been dealing with it", 13.54, 14.60), en("for over 10 years.", 14.64, 15.90), 16.38, hl=[2, 4])
cap("C08", en("So honestly,", 16.44, 17.30), en("for the first time", 17.82, 18.70), 18.86, hl=[2, 4])
cap("C09", en("in my life, I looked in the mirror", 18.88, 19.80), en("happy with my teeth.", 19.82, 20.30), DUR - 0.04, hl=[0, 1])

# statik: neredeyse sabit, çok yavaş zoom (HAM 4K -> %50 = 1080)
hamScale = [[0, 50.0], [DUR, 51.6]]

# Ara sahneler (TAM EKRAN, blur-crossfade): file, name, a, b, src
boxes = [
    ["b_ted.mp4", "ARA SAHNE tedavi, nazik (DJI 0386)", 2.60, 4.40, 0.30],
    ["b_door.mp4", "ARA SAHNE kapıdan giriş (DJI 0391)", 6.25, 8.40, 0.30],
    ["b_rec.mp4", "ARA SAHNE resepsiyon (DJI 0392)", 9.30, 11.10, 0.30],
    ["b_ted2.mp4", "ARA SAHNE tedavi süreci (DJI 0388)", 13.55, 15.95, 0.30],
    ["b_smile.mp4", "ARA SAHNE memnun gülüş (DSCF6687) — sona kadar", 19.15, DUR + 0.42, 0.30],
]
BOX = None

# statik video: pop yok, sadece çok kısık yumuşak geçiş sesleri
SL, TH, SP = "slow_swoosh.mp3", "thin_swoosh.mp3", "sparkle.mp3"
sfx = [[TH, 0.02, -21]]
for b in boxes:
    sfx.append([SL, round(b[2] - 0.05, 2), -26])
sfx.append([SP, 19.82, -24])

D = dict(dur=DUR, fps=25, compName="CRASIVA_6", ham=A + "ham_grade.mp4", assets=A, log=V + "/ae_build_log.txt",
         aep=ROOT + "/PSD/CRASIVA_6_AE.aep",
         white=[1, 1, 1], blue=[0.18, 0.42, 1.0], navy=[0.024, 0.10, 0.33], dark=[0.05, 0.19, 0.60],
         caps=caps, hamScale=hamScale, boxes=boxes, box=BOX, sfx=sfx, voiceOffset=0.045,
         voiceFile="ses_podcast.wav", voiceName="SES (podcast'ten geçirilmiş)", altVoice="voice_ham.wav",
         music=dict(file="music_house.mp3", offset=14.0, db=-22))

helpers = open(os.path.join(SK, "qr4_lib.jsx"), encoding="utf-8").read().split("    // ---------- build ----------")[0].replace(
    "impCache[path] = it;", "try { if (it.width > 0) it.pixelAspect = 1; } catch (e) {}\n        impCache[path] = it;")
build = open(os.path.join(V, "crasiva_build_part.jsx"), encoding="utf-8").read()
out = os.path.join(V, "crasiva_build.jsx")
with open(out, "w", encoding="utf-8-sig") as f:
    f.write("var D = " + json.dumps(D, ensure_ascii=False) + ";\n" + helpers + build)
with open("/Volumes/Lexar/_work_crasiva6/run.jsx", "w", encoding="utf-8-sig") as f:
    f.write('try { $.evalFile(new File("%s")); } catch (e) { var f = new File("%s/ae_run_err.txt"); f.open("w"); f.write(e.toString() + " line " + e.line); f.close(); }' % (out, V))
print("captions", len(caps), "cutaways", len(boxes), "->", out)
for c in caps: print(c["name"], c["size"], c["text"])
