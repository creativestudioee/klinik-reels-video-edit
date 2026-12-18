#!/usr/bin/env python3
"""AF.aep (Crasiva 2, kullanıcının düzenlediği) -> İngilizce altyazı + kayıp dosya bağlama.
Layer zamanlarına dokunmaz; L1 typing/imleç ve L2 kelime keyleri mevcut zaman aralığında yeniden kurulur."""
import json, os
from PIL import ImageFont
FONT = ImageFont.truetype(os.path.expanduser("~/.reels-tools/fonts/ProximaNova-Bold.otf"), 100)
W = lambda t: FONT.getlength(t)              # 100 px'te genişlik
MAXW = 900
def fit(t, s): w = W(t) * s / 100; return s if w <= MAXW else int(s * MAXW / w)

# name, L1, L2, hl (L2 kelime aralığı), hook?
C = [
 ("C01", "My teeth have troubled me", "since middle school,", None, 1),
 ("C02", "so I wanted to have", "everything done here.", None, 1),
 ("C03", "And I started", "zirconia", [0, 1], 0),
 ("C04", "crown", "treatment.", None, 0),
 ("C05", "Now I'm in the middle of", "an implant process.", [1, 2], 0),
 ("C06", "Structurally, my teeth,", "as the doctors told me,", None, 0),
 ("C07", "were basically", "like limescale.", [1, 2], 0),
 ("C08", "Their structure", "had defects.", None, 0),
 ("C09", "That's why I sat in", "so many dentist chairs.", None, 0),
 ("C10", "But the reason", "I stayed here", None, 0),
 ("C11", "is that they truly", "inspire trust.", [1, 2], 0),
 ("C12", "Throughout healing", "and treatment,", None, 0),
 ("C13", "our doctors approached me", "with empathy", [1, 2], 0),
 ("C14", "and were", "so understanding.", [1, 2], 0),
 ("C15", "That's", "the reason", None, 0),
 ("C16", "I chose to continue", "the whole process here.", None, 0),
 ("C17", "For the first time in my life,", "happy with my teeth,", [0, 1], 0),
 ("C18", "I looked", "in the mirror.", None, 0),
]
caps = []
for name, l1, l2, hl, hook in C:
    s1 = fit(l1, 70 if hook else 62); s2 = fit(l2, 120 if hook else 112)
    caps.append(dict(name=name, l1=l1, l2=l2, hl=hl, s1=s1, s2=s2,
                     w1=[round(W(l1[:i]) * s1 / 100, 1) for i in range(len(l1) + 1)],
                     words1=[len(w) for w in l1.split(" ")], words2=[len(w) for w in l2.split(" ")]))
A = "/Users/yasaamedia/Desktop/Elyas/Crasiva/2-/VİDEO/AE_assets/"
relink = {
 "/Volumes/Lexar/DJI/DJI_20261107115952_0386_D.MP4": "/Volumes/Lexar/Crasiva/DJI/DJI_20261107115952_0386_D.MP4",
 "/Volumes/Lexar/DJI/DJI_20261107120010_0387_D.MP4": "/Volumes/Lexar/Crasiva/DJI/DJI_20261107120010_0387_D.MP4",
 "/Volumes/Lexar/DJI/DJI_20261107120037_0390_D.MP4": "/Volumes/Lexar/Crasiva/DJI/DJI_20261107120037_0390_D.MP4",
 "/Volumes/Lexar/HER ŞEY/DSCF6686.JPG": "/Volumes/Lexar/Crasiva/DSCF6686.JPG",
 "/Volumes/Lexar/HER ŞEY/DSCF6687.MOV": "/Volumes/Lexar/Crasiva/DSCF6687.MOV",
 "/Users/yasaamedia/Downloads/ssstik.io_1794321088532.mp3": A + "ssstik_muzik_kurtarilan.wav",
}
D = dict(caps=caps, relink=relink, maxw=MAXW, comp="CRASIVA_2",
         src="/Users/yasaamedia/Desktop/Elyas/Crasiva/2-/PSD/AF.aep",
         out="/Users/yasaamedia/Desktop/Elyas/Crasiva/2-/PSD/AF_EN.aep",
         log="/Volumes/Lexar/_work_crasiva2b/en_log.txt")
here = os.path.dirname(os.path.abspath(__file__))
body = open(os.path.join(here, "af_en_part.jsx"), encoding="utf-8").read()
with open("/Volumes/Lexar/_work_crasiva2b/af_en.jsx", "w", encoding="utf-8-sig") as f:
    f.write("var D = " + json.dumps(D, ensure_ascii=False) + ";\n" + body)
for c in caps: print(c["name"], c["s1"], c["s2"], "|", c["l1"], "/", c["l2"])
