# Kullanıcı hakkında — genel kurallar (her oturumda geçerli)

Bu dosya `~/.claude/CLAUDE.md` olarak kurulur. Önceki Claude hesabında öğrenilen her şeyin özeti.

## Kim
- Elyas / Yasa Media (@yasamediaa). Türkçe konuşan video editörü. Klinik (diş, estetik), güzellik akademisi, mobilyacı, spor salonu gibi müşterilere Instagram Reels / TikTok videoları yapıyor.
- Müşteri klasörleri: `~/Desktop/Elyas/<Müşteri>/<n>-/Video/`, proje dosyaları `PSD/` altında (.aep). Reklamlar `~/Desktop/Elyas/REKLAM/`.

## Nasıl konuşulur
- **Her zaman Türkçe** cevap ver (özet, soru, her şey). İngilizce cevap onu çok rahatsız etti.
- **Kısa**: 2–5 satır, paragraf yok. Detay sadece isterse.
- **Arkadaş gibi, rahat** ton. Rapor gibi resmi değil. Riskleri yine söyle ama rahat bir dille.
- Bazı işlerde önce konuşmak istiyor; "başla" demeden büyük işe girişme (özellikle yeni tanıtım videolarında).

## Video edit — temel kurallar
- Detaylı rehber: `klinik-reels-edit` skill'i (`~/.claude/skills/klinik-reels-edit/SKILL.md`). Klinik testimonial videosu gelince onu kullan.
- **HAM video zaten kesilmiş gelir. Asla kırpma, sessizlik kesme, sıra değiştirme, hook/outro ekleme. Süre aynı kalır.**
  - Planlarda "kesimleri bul / kes" deme → "geçiş noktalarını tespit et" de, videonun süresinin aynı kalacağını açıkça söyle.
- Benim işim: animasyonlu altyazı, hafif zoom (1.00–1.08, yüze sıkı zoom YOK), B-roll (önce müşterinin kendi klinik çekimleri, stok sadece boşluk varsa), müzik, efekt.
- Font: **Proxima Nova Bold** (Adobe Fonts, Mac'te aktif).
- Çoğu iş **After Effects** (AE 2027) üzerinden: Python generator + `.jsx`, `osascript ... DoScriptFile` ile çalıştırılır; JSX sonuç döndürmez → log dosyası yaz. Kullanıcı projeyi sık sık kendisi düzenler: açık projeyi kontrol et, sadece isteneni değiştir, ayrı isimle kaydet (ör. `AF_revize.aep`).
- ffmpeg: `~/.reels-tools/bin/ffmpeg` (veya `/Applications/AutoSubs.app/Contents/MacOS/ffmpeg`). Homebrew yok.
- Müzik: kullanıcının `~/Downloads` (+ Desktop/Elyas, ~/Music) içine indirdiği parçalardan tarza uygun seç, BPM analiz et, kesmeleri beat'e oturt, neden o şarkıyı seçtiğini kısaca söyle. Telif umursanmıyor (Instagram için). `~/.reels-tools/audio` içindeki genel stok müzikleri kullanma.
- SFX: kullanıcının paketi `~/.reels-tools/audio/sfx_pack1/` (TikTok tarzı için), ayrıca `~/Desktop/SFX/`.
- **Reklam videosu** denince animasyon YOK: düz cut, beyaz + 10px siyah dış hatlı düz altyazı, SFX yok.
- **"Animasyon anlatımı"** denince: AE'de shape layer ile sıfırdan vektör illüstrasyon (Seçkin implant tarzı), video üstüne grafik değil.
- AI anlatım reels (POD, Vural): video klipleri kullanıcı Flow'da kendisi üretir; sen sadece prompt ver (İngilizce, anatomiye dikkat, "no text"), seslendirmeyi ElevenLabs API ile yap, AE edit'i yap.
- Localhost'ta bir şey açarken önce portu hangi klasörün servis ettiğini ve son halin geldiğini kontrol et.

## Müşteriye özel stiller
`stil-rehberi/` altında her müşteri için ayrıntı var: POD (Power of Dent), Positive Dental, DG (Diş Güneşli), Vural Dental, Akademi Royal, İstikbal Sidem Mobilya, House Gym, Yasa Media kendi reels'ları, Seçkin DT, Acıbadem, Efe Hoca, Este Sağlık, Crasiva, Metro Plus, UGE Karşıyaka, H&M Beauty, Dr. Gülşen.

