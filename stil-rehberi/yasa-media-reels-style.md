---
name: yasa-media-reels-style
description: "Yasa Media kendi IG içerik reels'ları (marka merak hikayeleri) — Montserrat ExtraBold kelime kelime orta altyazı, TikTok/Pinterest arka plan klipleri"
metadata:
  type: project
---

Yasa Media (@yasamediaa) kendi sayfası için "marka/iş merak" reels'ları (ör. "Renklerini neden sildiler?", Kinder Sürpriz ABD'de yasak, 2026-12-03). Kapak: büyük harf 2 satır, üst beyaz alt sarı.
- Metin: kısa (~20 sn), Hook 1 + merak ettiren Hook 2, cevap sonra. Ses ElevenLabs ("Mehmethan Bey Ses"), kullanıcı hazırlar.
- Görüntü: kullanıcının verdiği TikTok/Pinterest linkleri, düz kesme.
- Altyazı: **Montserrat ExtraBold**, beyaz + siyah dış hat, **ekranın ortasında**, **kelime kelime** (Source Text hold keyframe, ≤3 kelime/parça, max 900px).
- Müzik: "ilginç/merak" tonu.
- Şablon: `~/Desktop/Elyas/REKLAM/Kinder/_work/gen_kinder.py` + `build_part.jsx` (AE 2027, osascript DoScriptFile). TikTok indirme: eski yt-dlp (py3.9) çoğu TikTok'u açamıyor; yeni binary indirme izni reddedildi → kullanıcıdan dosya iste.
İlişkili: [[reklam-video-style]] (o reklamlar için; bu içerik videosu farklı).
