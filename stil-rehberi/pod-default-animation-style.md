---
name: pod-default-animation-style
description: "Power of Dent (POD, ~/Desktop/Elyas/POD) videos default to the POD 2 implant-vs-köprü animation style"
metadata:
  type: feedback
---

From now on, every Power of Dent (POD) video uses the POD 2 "İmplant vs Köprü" animation style (2026-11-10). That means:
- stock photo cards held in the doctor's hands (tracked with handpose)
- a hook title behind the masked speaker
- explainer cards whose cut-out parts drop and seat into place on the spoken word
- green rings and pill chips, digital zoom inside the cards
- a compare section with a tick badge
- motion blur on

Template: `~/Desktop/Elyas/POD/2-/Video/gen_pod2.py` + `pod2_build_part.jsx`. Details are in the klinik-reels-edit skill.

**Why:** the user loved it ("inanılmaz güzel olmuş") and said "bundan sonra power of dentte bu animasyon tarzından ilerleyeceğiz".

**How to apply:** for any new POD video, start from the gen_pod2 template instead of the older card-only gen_pod1 style. The user often renders in AE themselves, so check which project is open before saving.
