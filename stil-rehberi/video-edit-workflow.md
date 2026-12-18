---
name: video-edit-workflow
description: "User sends already-cut vertical videos; Claude only adds captions, light zooms, occasional B-roll, music and effects — never re-cuts"
metadata:
  type: feedback
---

The user (Turkish-speaking video editor, clinic testimonial content e.g. Acıbadem) sends videos that are ALREADY CUT and final in length. Claude's job: add animated captions, light zoom in/out, occasional B-roll (stock or the client's own clinic/treatment footage), background music and effects. Do not trim, cut silences, or pad length to hit a target duration.

**Why:** The first test (2026-11-01, Ham.mp4) was misread as a raw clip; Claude added a flash-forward hook and a CTA outro to reach 25s, which wasn't wanted.

**How to apply:** Keep the source timeline as-is. Prefer the client's own clinic footage over stock when provided; analyze it by sampling frames into contact sheets. A detailed style guide/skill will come later from the user — now saved as the user skill `~/.claude/skills/klinik-reels-edit` — follow it.

Style (2026-11-01): captions in Proxima Nova Bold (Adobe Fonts, activated on the Mac; libass needs the .otf copied to a fontsdir — find it via `system_profiler SPFontsDataType`). Zoom: frame stays essentially fixed, only slow, subtle push-in/pull-out (~1.00–1.08); never punch-in tight on the face — the first test's 1.5x+ face zooms were too much.
