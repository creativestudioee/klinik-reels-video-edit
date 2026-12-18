# Klinik Reels — Video Edit Rehberi

Klinik (diş, estetik) ve marka videolarını Instagram Reels / TikTok için düzenleme rehberi ve Claude skill'i.
After Effects + Python + ffmpeg ile çalışır.

## İçindekiler
| Klasör | Ne var |
|---|---|
| `CLAUDE.md` | Genel çalışma kuralları (Türkçe, kısa cevap, HAM videoyu asla kesme…) |
| `skills/klinik-reels-edit/` | Claude Code skill'i: SKILL.md + AE/Python scriptleri |
| `stil-rehberi/` | Müşteri ve format bazlı stiller (reklam, klinik reels, animasyon anlatımı, AI reels, müzik seçimi…) |
| `reels-tools/` | Hafif SFX'ler (whoosh, pop, sparkle, sfx_pack1) ve Python paket listesi |

## Claude Code'a kurulum
```bash
git clone https://github.com/creativestudioee/klinik-reels-video-edit.git
mkdir -p ~/.claude/skills
cp -R klinik-reels-video-edit/skills/klinik-reels-edit ~/.claude/skills/
cp klinik-reels-video-edit/CLAUDE.md ~/.claude/CLAUDE.md
```

Gereken: After Effects, Proxima Nova Bold (Adobe Fonts), Python 3 (`pip install -r reels-tools/requirements.txt`).
