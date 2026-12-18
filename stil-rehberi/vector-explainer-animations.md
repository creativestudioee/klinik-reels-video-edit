---
name: vector-explainer-animations
description: "Animasyon anlatımı" isteyince = AE'de sıfırdan shape-layer vektör illüstrasyon (Seçkin implant tarzı), video görüntüsü değil
metadata:
  type: feedback
---

Kullanıcı bir klinik için "animasyon / animasyon anlatımı" (ElevenLabs sesli) istediğinde, gerçek video/still üstüne grafik DEĞİL; After Effects'te shape layer'larla **sıfırdan çizilmiş vektör illüstrasyon** istiyor (Seçkin DT 8- implant videosu referans). 2026-12-02'de still+çizgi yaklaşımımı "dur yanlış yapıyorsun, sıfırdan animasyon yapacağız" diye durdurdu.

**Why:** Seçkin implant animasyonunu (koyu gradyan bg + ışın/partikül, illüstre diş/diş eti/kemik, üstte altyazı hapı, sağ üstte logo rozeti, etiket çipleri, kart listesi, logo sonu) beğenmişti; aynı formatı başka kliniklere istiyor.
**How to apply:** Kaynak script: `~/Library/Application Support/Claude/scratch-workspaces/.../SeckinDent_Implant_DE/build_seckindent_implant.jsx` (helper'lar K/smooth/SL/GRP/CHIP/PILL/TXT). Yeni örnek: `~/Desktop/Elyas/DG/Kasın/Gülüş Tasarımı/Video/` (_head.jsx + _helpers_seckin.jsx + _body.jsx → dg_gulus_build.jsx). Parent bağlayınca child'a SCL 100 / ROT 0'ı yeniden ver (AE telafi ediyor). Shape group referansını yeni grup ekledikten sonra yeniden al ("Object is invalid"). DG için sonda beyaz fonda logo ([[dg-klinik-no-brand]]).
