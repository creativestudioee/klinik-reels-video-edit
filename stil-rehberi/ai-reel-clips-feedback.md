---
name: ai-reel-clips-feedback
description: For AI explainer reels the user generates the clips himself (Flow); API-made Veo clips were rejected as anatomically wrong
metadata:
  type: feedback
---

For AI explainer reels (POD, Vural), give the user the scene prompts and let him generate the clips himself in Flow; I generate only the voiceover via the ElevenLabs API ([[elevenlabs-api]]) and do the AE edit.

**Why:** 2026-12-08, POD AI reel #2 (yirmilik diş): clips I made via ElevenLabs Flows API (Veo 3.1, ~9.7k credits per 8 s 1080p clip) came out anatomically wrong (gums like lips, red blobs); user: "video bok gibi olmuş… sen bana promtları ver ben videoları yaptırayım en iyisi". He picks good takes himself.

**How to apply:** don't auto-generate video clips unless he asks again; write anatomy-explicit prompts ("realistic 3D dental education animation", correct tooth proportions, "no lips"), note per-scene edit lengths, and wait for his clips.
