---
name: positive-dental-style
description: "Positive Dental Studio videoları — müzik yok, kısık SFX, gradient yok, profesyonel; \"O mu bu mu\" kart şablonu"
metadata:
  type: project
---

Positive Dental Studio (yeni müşteri, 2026-12-02, klasör `~/Desktop/Elyas/Positive Dental/<n>-/Video/`). Kullanıcı istekleri: **müzik yok**, SFX normalden kısık (whoosh ~0.08–0.10, pop ~0.13), **altyazıda gradient yok** (beyaz + vurgu kelime düz mavi #1FA3DC), profesyonel görünüm. Marka: siyah yazı + mavi "+" (logo).

1- "O mu bu mu" (10 soru, hekim siyah formalı): Pillow compositor `1-/Video/_work/build.py` + parametrik gülüş illüstrasyonları `illus.py` (yuvarlak/köşeli, şeffaflık, geniş/dar, köpek dişi, simetri, gülüş hattı, diş eti, doku, renk). Seçenek söylenince kart girer, cevapta seçilen kart büyür + mavi çerçeve + tik, diğeri koyulaşır. Üstte "+ O MU, BU MU? n/10" hap. Sonda 2 sn logo kartı. İlişkili: [[reklam-video-style]] değil (bu klinik videosu).

2- "Al ya da alma" (2026-12-02): kullanıcı **After Effects'te** çalışmamı istedi ve görselleri **kendim çizmemi değil internetten bulmamı** istedi (lisanslı: Commons CC0/CC BY, Pexels). Her ürün tek kart; AL = yeşil tik (trim path) + yeşil çerçeve + "AL" hap; ALMA = soluk kart + kırmızı X (trim path) + "ALMA"; belirsiz = mavi "DOKTORUNA SOR". Sonda **animasyonlu logo outro** (temiz zemin plakası + "+" dönerek gelir + yazı maskeyle soldan açılır; CC Light Sweep maskeli katmanda kutu izi bırakıyor, kullanma). Generator: `2-/Video/_work/gen_ae2.py` + `assets.py`; render AE render queue `rq.jsx`.

Revize 1- (2026-12-07): kullanıcı çizim illüstrasyonları istemedi → **gerçek gülüş fotoğrafları** (kendi gönderdikleri; eşleşmeyen seçenek için Pexels). Seçimden sonra onay SFX'i `~/Desktop/SFX/Correct.mp3` (pop'tan ~7 dB yüksek, seviyeyi -7 dB düşür). Kullanıcı projeyi kendisi düzenliyor (`PSD/AF.aep`: müzik + HAM precomp ekledi) → onun projesinde sadece istenen şeyi değiştir, ayrı isimle kaydet (`AF_revize.aep`). Kart değişimi = footage `replace()` ile `card*_v2.png`.

Revize 2- (2026-12-07, müşteri): kart girişinde **klasik woosh** (`~/Desktop/SFX/Wooshps.mp3` ilk woosh 0.10–0.50 sn), AL'da **money/cash** (`~/Desktop/SFX/Money Sound.mp3` 2.86–4.70 sn), ALMA'da **denied** (`~/Downloads/Correct and wrong sound effect…mp4` ikinci ses 5.28–6.25). Altyazı **hızlı akış**: en fazla 2 kelimelik parçalar, kelime girişi 0.06 sn. Bundan sonraki Positive Dental videolarında da bu SFX seti ve hızlı altyazı varsayılan.

4- "20 paran var" açık artırma (2026-12-15, TikTok tarzı, 2 hoca + sunucu): kullanıcı Efe Hoca 7'nin **fontunu (Proxima Nova Bold) ve seslerini (tt_woosh/tt_click)** beğendi, "mantığı çok iyi anladın" dedi → TikTok formatlarında bu set. Konuşana komik hafif zoom (yüz sabit, 1.22–1.35). Konuşmacı tespiti: Vision yüz landmark'ı ile dudak hareketi (`4-/Video/_work/mouth.swift`). Generator `4-/Video/_work/gen4.py` + `pd4_build_part.jsx` + `assets4.py`.
