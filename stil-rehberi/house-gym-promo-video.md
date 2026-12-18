---
name: house-gym-promo-video
description: House Gym promo video (2026-11-14) — approved; how it was built and where it lives
metadata:
  type: project
---

On 2026-11-14 the user approved the first House Gym promo video as-is: vertical 1080x1920, 20.5 s, dark style with the site's heartbeat→logo loader as intro and outro, app screens in a 3D phone, effect sounds only (music added later in Instagram/TikTok). Files are in `tanitim-video/` in the site folder: `sahne/index.html` (animation, HG.seek(t)), `araclar/hgvideo` (Swift renderer: WKWebView frames → MP4, synthesized SFX), `araclar/demo_sunucu.py` (fake demo member "Ahmet Yılmaz" so no real data), and the output in `cikti/`.

**Why:** The user wanted a professional motion-graphics video like the reference videos (a Gojek ad and an inDrive concept video) and picked the dark style. Hook: "Çanakkale'de Bir İlk".

**How to apply:** For new videos, reuse this pipeline: this Mac has no ffmpeg, node or PHP. Serve the folder over http (file:// hangs) and cache-bust the URL. Ask before starting; the user wants to talk first and start only when they say "başla". Palette: [[house-gym-brand-palette]].
