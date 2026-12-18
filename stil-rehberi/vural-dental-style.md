---
name: vural-dental-style
description: "Vural Dental (@vuraldental) AI reels style — photoreal 3D medical animation, white rounded caption box, logo top-left"
metadata:
  type: project
---

Vural Dental AI reels (ref: 3 Dec 2026 şeffaf plak reel, ~50s): photorealistic 3D medical animation (mouth macro, anatomical cross-sections, cells), slow camera moves, ends with product hero shot. Calm Turkish VO, "nasıl çalışır?" hook. Captions: black bold sans text in white rounded box, lower third, 1–2 lines. Small Vural Dental logo pill top-left. User generates clips in Google Flow from my prompts, voice separately; work folder `VuralDental/`.

**Why:** user makes recurring AI explainer reels for this clinic.
**How to apply:** keep this look for new Vural Dental videos; prompts in English with no-text suffix, 9:16, 8s clips. See also [[positive-dental-style]].

Workflow that worked (2026-12-04, implant reel): built the AE comp via `osascript ... DoScriptFile x.jsx` (AE 2027; results don't come back, so write a log file from the JSX); ffmpeg is only at /Applications/AutoSubs.app/Contents/MacOS/ffmpeg; no whisper, so I timed captions from silencedetect pauses + the known script. Logo file: `VuralDental/implant-ai-video/klipler/logo.png` (from Downloads "Vural Dental Yeşil Logo.png"). Captions use Montserrat-Bold 46px in a white box with radius 26, y=1450; logo pill sits at (170,330).
