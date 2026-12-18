---
name: reklam-video-style
description: "Reklam (ad) videoları = düz cut montaj + düz altyazı; animasyon, geçiş, zoom, SFX yok"
metadata:
  type: feedback
---

Reklam videolarında (dış ses + müşteri çekimleri, ör. H&M Beauty Vacu Activ 2026-11-30, önceki mobilyacı reklamı) kullanıcı HİÇ animasyon istemiyor:
- Altyazı: Proxima Nova Bold, beyaz, **siyah dış hat 10 px**, ekrana direkt gelip direkt gider (kelime kelime build, blur, gradient, fade yok). Cümle parçaları, gerekirse 2 satır, alt orta.
- Görüntü: düz kesme (cut). Geçiş, snap/blur, zoom/push-in, açılış defocus yok. CTA paneli/buton/glass kart yok — son cümle de düz altyazı.
- Whoosh/pop SFX yok; sadece dış ses + altta müzik.
- Her ses (hook varyasyonu) için ayrı .aep, REKLAM klasörünün köküne. Cümleye uymayan yere stok gerekiyorsa sadece söyle; kullanıcı Pinterest vb. bulup koyar (AE'de kırmızı etiketli "STOK" yer tutucu katman bırak).

**Why:** "REKLAM VİDEOSU YAPIYORUZ" — klinik reels stilini (word-build altyazı, geçişler) reddetti, iki kez düzeltti.
**How to apply:** REKLAM klasöründe / "reklam videosu" denince klinik-reels-edit skill'inin animasyonlu stilini KULLANMA. Şablon: `~/Desktop/Elyas/REKLAM/Video/gen_hm.py` + `hm_build_part.jsx`. Bkz. [[reply-in-turkish]].

Hook varyasyonlu klinik reklamı (Dr. Gülşen REKLAM-2, 2026-12-04): her ses ayrı aep, müşterinin klasöründe `<Klinik>/REKLAM-N/PSD/Hook-1.aep`, `Hook-2.aep` (kullanıcı istedi). Ana bölüm çekimleri iki videoda aynı, kesimler her sesin kendi kelime zamanına göre. "Mixed" = farklı hastaları karıştır ama bir videoda aynı kişiyi 3 kez gösterme. Şablon: `Gülşen/REKLAM-2/gen_reklam2.py`.
