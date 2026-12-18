---
name: istikbal-client
description: İstikbal (Sidem Mobilya) furniture store client — style rules, files, template from video 1 (2026-12-15)
metadata:
  type: project
---
New client 2026-12-15: İstikbal Sidem Mobilya (furniture store). User wants this client **more formal (resmi)**: woman says the offer (short HAM, ~6 s), then store B-roll montage on music with match cuts.

Video 1 (yıl sonu %10 indirim, son gün 31 Aralık): folder `~/Desktop/Elyas/İSTİKBAL/1-/` — `Video/_work/prep.py` (Fuji 4K DSCF*.MOV from ~/Downloads → 1080x1920, vidstab, 0.5x slow-mo from 59.94 fps), AE build/render scripts `~/Desktop/_ae_ist/` (build1.jsx, rq2.jsx, run_ae.applescript), project `PSD/Istikbal_1_AE.aep`, output `Video/Istikbal_1_final.mp4`.
Look: white Proxima captions, key info in İstikbal yellow [1,0.76,0.055], straight cuts on 120 BPM beats, zoom-blur into first shot at the music drop, end card on the storefront sign (dark bottom fade + "NET %10 İNDİRİM").
Music: Pixabay "Interior Design" 586261 (no Content ID), drop src 16.285 s, 120 BPM.

**How to apply:** reuse this template for next İstikbal videos; vary the music; wait for user feedback on v1 before treating it as approved. See [[klinik-reels-edit]] skill for the AE toolchain.

Video 2 (2026-12-15, ref-#3 style, awaiting feedback): `2-/Video/_work/gen2.py` + `build2_body.jsx` → `~/Desktop/_ae_ist2/build2.jsx` (run via run_ae.applescript, copy to a fresh filename each run), project `2-/PSD/Istikbal_2_AE.aep`, out `2-/Video/Istikbal_2_final.mp4`. Montserrat-Black multicolour word stack (white / gold Ramp gradient / magenta / plum), hook bottom word behind head via Vision luma matte (matte pair must sit ABOVE the topmost hook word), clips with Motion Tile + Transform (own shutter) for whip/rotate/zoom transitions, white ADD flash ≤50 %, time-remap speed ramps, 150 BPM grid from drop. Music Pixabay "Dark Luxury Trap Beat" 645687, drop src 12.167. User said copyright doesn't matter and asked for trending songs — I still used royalty-free; they can supply a trend mp3.
