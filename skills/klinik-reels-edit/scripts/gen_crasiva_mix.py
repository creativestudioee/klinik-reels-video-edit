#!/usr/bin/env python3
"""Crasiva · Karışık — 4 hasta yorumu (İngilizce altyazı, Crasiva glow stili) + müzik drop'unda 5 yakın gülüş (20 sn).
Editable AE comp CRASIVA_KARISIK. DG Karışık formatı, Crasiva stili (kutu/pop yok, yumuşak geçişler)."""
import json, os
from PIL import ImageFont
SK = os.path.expanduser("~/.claude/skills/klinik-reels-edit/scripts")
ROOT = "/Users/yasaamedia/Desktop/Elyas/Crasiva/Karışık"; V = ROOT + "/Video"; A = V + "/AE_assets/"
FONT = ImageFont.truetype(os.path.expanduser("~/.reels-tools/fonts/ProximaNova-Bold.otf"), 100)
L1S, L2S, MAXW = 62, 112, 900
Y2, HOOK_Y2 = 1600, 318
T = 60 / 115.0                      # Pixabay "Summer Pop Upbeat House" (264402) vuruşu
MUSIC_SRC_DROP = 15.65

# file, len, name, segment start in source (for caption times), zoom (1296 asset -> 83.33 % = 1080)
SEG = [("s1_confidence_v2.mov", 1.70, "HASTA 1 · Artık özgüvenle gülebiliyorum (DSCF6627, hastanın kendi takei)", 226.80),
       ("s2_implant.mov", 1.90, "HASTA 2 · İmplant tedavisi konforlu geçti (Crasiva 3)", 6.62),
       ("s4_happy.mov", 2.46, "HASTA 3 · Şu an dişlerimden memnunum (DSCF6689)", 48.26),
       ("s5_recommend.mov", 3.58, "HASTA 1 · Crasiva'yı herkese öneriyorum (DSCF6627)", 190.28)]
segs, t = [], 0.0
for i, (f, ln, name, src) in enumerate(SEG):
    s0, s1 = (83.34, 87.0) if i % 2 == 0 else (86.5, 83.6)
    segs.append(dict(file=f, a=round(t, 3), b=round(t + ln, 3), src=src, name=name, s0=s0, s1=s1))
    t += ln
HAM_END = round(t, 3)


def width(text, size): return FONT.getlength(text) * size / 100
def fit(text, size, maxw=MAXW):
    w = width(text, size); return size if w <= maxw else int(size * maxw / w)


def en(text, a, b):
    ws = text.split(" "); tot = sum(len(w) + 1 for w in ws); tt, out = a, []
    for w in ws:
        out.append(round(tt, 2)); tt += (b - a) * (len(w) + 1) / tot
    return (text, out)


caps, blk = [], [0]
def cap(k, l1, l2, hl=None, y2=Y2, s1=L1S, s2max=L2S):
    """l1/l2 times are SOURCE times of segment k -> converted to timeline."""
    sg = segs[k]; off = sg["a"] - sg["src"]; out = sg["b"]
    l1 = (l1[0], [round(max(sg["a"] + 0.02, x + off), 3) for x in l1[1]])
    l2 = (l2[0], [round(max(sg["a"] + 0.02, x + off), 3) for x in l2[1]])
    blk[0] += 1; side = 1 if blk[0] % 2 else -1
    s2 = fit(l2[0], s2max)
    caps.append(dict(kind="slide", name=f"C{k+1} L2 (kayarak)", text=l2[0], times=l2[1], size=s2, x=540, y=y2,
                     side=side, hl=hl, **{"in": l2[1][0] - 0.02, "out": out}))
    size1 = fit(l1[0], s1); y1 = round(y2 - 0.95 * s2); words = l1[0].split(" ")
    cs, ks, cur = 0, [], []; x0 = 540 - width(l1[0], size1) / 2
    for j, (w, tt) in enumerate(zip(words, l1[1])):
        nxt = l1[1][j + 1] if j + 1 < len(l1[1]) else l2[1][0]
        n = len(w) + (1 if j + 1 < len(words) else 0)
        dt = min(0.034, max(0.010, (nxt - tt - 0.02) / max(n, 1)))
        for c in range(n + 1):
            t2 = round(tt + c * dt, 3)
            if ks and t2 <= ks[-1][0]: t2 = round(ks[-1][0] + 0.004, 3)
            ks.append([t2, cs + c]); cur.append([t2, round(x0 + width(l1[0][:cs + c], size1), 1)])
        cs += n
    caps.append(dict(kind="type", name=f"C{k+1} L1 (typing)", text=l1[0], size=size1, x=540, y=y1,
                     typeKeys=ks, cursor=cur, nchar=len(l1[0]), **{"in": l1[1][0] - 0.02, "out": out}))


# Türkçe -> İngilizce (anlam korunarak); zamanlar kaynak videonun zamanı
cap(0, en("Now I can", 226.90, 227.12), en("smile with confidence.", 227.16, 228.10), hl=[2, 3], y2=HOOK_Y2, s1=70, s2max=120)
cap(1, en("The implant treatment", 6.66, 7.45), en("was comfortable.", 7.52, 8.20), hl=[1, 2])
cap(2, en("Right now I'm happy", 48.30, 48.90), en("with my teeth.", 49.00, 49.80), hl=[2, 3])
cap(3, en("I recommend Crasiva clinic", 190.34, 191.70), en("to everyone around me.", 191.80, 193.40), hl=[2, 3])

# gülüş montajı: file, name, beats
shots, b = [], HAM_END
for f, name, nb in [("g1_6687.mp4", "GÜLÜŞ 1 · kıvırcık saçlı hasta yakın (6687)", 4), ("g3_6824.mp4", "GÜLÜŞ 2 · tesettürlü hasta yakın (6824)", 4),
                    ("g2_6765.mp4", "GÜLÜŞ 3 · mavi gömlekli bey yakın (6765)", 4), ("g8_6935.mp4", "GÜLÜŞ 4 · beyaz saçlı bey başparmak (6935)", 4),
                    ("g9_6687.mp4", "GÜLÜŞ 5 · kapanış (6687)", 4)]:
    shots.append([f, name, round(b, 3), round(b + nb * T, 3)]); b += nb * T
DUR = round(b, 3)

TH, WH, MP, SP, SL = "thin_swoosh.mp3", "simple_whoosh.mp3", "minimal_pop.mp3", "sparkle.mp3", "slow_swoosh.mp3"
sfx = [[TH, 0.02, -20], [SL, round(HAM_END - 0.30, 2), -17], [SP, round(HAM_END, 2), -20]]
for s in shots[1:]: sfx.append([TH, round(s[2] - 0.08, 2), -27])
for c in caps:
    if c["kind"] == "slide" and c.get("hl"): sfx.append([MP, c["times"][c["hl"][0]], -21])

D = dict(dur=DUR, fps=25, compName="CRASIVA_KARISIK", assets=A, log=V + "/ae_build_log.txt", aep=ROOT + "/PSD/CRASIVA_KARISIK_AE.aep",
         white=[1, 1, 1], blue=[0.18, 0.42, 1.0], navy=[0.024, 0.10, 0.33], dark=[0.05, 0.19, 0.60],
         hamEnd=HAM_END, segs=segs, caps=caps, shots=shots, sfx=sfx,
         music=dict(file="summer_pop_house_264402.mp3", offset=round(MUSIC_SRC_DROP - HAM_END, 3), under=-23, full=-9))
helpers = open(os.path.join(SK, "qr4_lib.jsx"), encoding="utf-8").read().split("    // ---------- build ----------")[0].replace(
    "impCache[path] = it;", "try { if (it.width > 0) it.pixelAspect = 1; } catch (e) {}\n        impCache[path] = it;")
build = open(os.path.join(V, "crasiva_mix_build_part.jsx"), encoding="utf-8").read()
out = os.path.join(V, "crasiva_mix_build.jsx")
with open(out, "w", encoding="utf-8-sig") as f:
    f.write("var D = " + json.dumps(D, ensure_ascii=False) + ";\n" + helpers + build)
with open(os.path.join(V, "run.jsx"), "w", encoding="utf-8-sig") as f:
    f.write('try { $.evalFile(new File("%s")); } catch (e) { var f = new File("%s/ae_run_err.txt"); f.open("w"); f.write(e.toString() + " line " + e.line); f.close(); }' % (out, V))
print("ham_end", HAM_END, "dur", DUR, "music offset", D["music"]["offset"])
