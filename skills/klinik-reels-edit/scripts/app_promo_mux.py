"""Mux QuantRadaar video with voice, soft SFX and music. Usage: quant_mux.py <video.mp4> <out.mp4> [--no-music]"""
import os, subprocess, sys

S = os.path.dirname(os.path.abspath(__file__))
FF = os.path.join(S, "bin", "ffmpeg")
A = os.path.join(S, "w2", "audio")
HAM = os.path.expanduser("~/Desktop/Elyas/QuantRadaar/2-Video/Video/Ham.mp4")
VID, OUT = sys.argv[1], sys.argv[2]
DUR = 21.68

SFX = [  # file, time, volume
    ("thin_swoosh.mp3", 0.05, 0.22),    # cover reveal
    ("simple_whoosh.mp3", 1.42, 0.30),  # headline wall
    ("simple_whoosh.mp3", 2.22, 0.24),  # back to room
    ("soft_pop.mp3", 2.45, 0.7),        # UI cards
    ("soft_pop.mp3", 4.12, 0.7),
    ("slow_swoosh.mp3", 5.95, 0.20),    # pull-back reveal
    ("sparkle.mp3", 7.04, 0.18),        # 3 gün ücretsiz
    ("minimal_pop.mp3", 9.62, 0.26),    # checklist ticks
    ("minimal_pop.mp3", 10.58, 0.26),
    ("minimal_pop.mp3", 11.80, 0.26),
    ("simple_whoosh.mp3", 13.62, 0.32), # zoom-through
    ("thin_swoosh.mp3", 16.37, 0.24),   # couch wall
    ("thin_swoosh.mp3", 19.52, 0.24),   # chart
    ("sparkle.mp3", 21.0, 0.2),         # CTA
]

args = [FF, "-y", "-v", "error", "-i", VID, "-i", HAM]
fc = ["[1:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,"
      "acompressor=threshold=-20dB:ratio=2.5:attack=5:release=90,loudnorm=I=-14:TP=-1.5:LRA=9,aresample=48000[voice]"]
mix = ["[voice]"]
for k, (f, t, v) in enumerate(SFX):
    args += ["-i", os.path.join(A, f)]
    ms = int(t * 1000)
    fc.append(f"[{2 + k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{k}]")
    mix.append(f"[s{k}]")
if "--no-music" not in sys.argv:
    args += ["-ss", "14.0", "-i", os.path.join(A, "music_house.mp3")]
    fc.append(f"[{2 + len(SFX)}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{DUR},"
              f"volume=0.14,afade=t=in:d=0.3,afade=t=out:st={DUR - 0.8:.2f}:d=0.8[mus]")
    mix.append("[mus]")
fc.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.95[aout]")
args += ["-filter_complex", ";".join(fc), "-map", "0:v", "-map", "[aout]", "-c:v", "copy",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), OUT]
subprocess.run(args, check=True)
