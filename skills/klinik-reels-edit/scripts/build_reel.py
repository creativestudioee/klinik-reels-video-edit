"""v2 captions (Pillow PNG overlays) — Seçkin DT — HAM-2 testimonial: masked hook, stabilized B-roll, smooth captions, soft SFX.
Usage: build2.py <out.mp4> [--no-music] [--preview]"""
import os, subprocess, sys

S = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(S, "w2")
FF = os.path.join(S, "bin", "ffmpeg")
SRC = os.path.expanduser("~/Desktop/Elyas/Seçkin DT/1-/Video/HAM-2.mp4")
FONTS = os.path.join(S, "fonts")
OUT = sys.argv[1]
NO_MUSIC = "--no-music" in sys.argv
PREVIEW = "--preview" in sys.argv
FPS, DUR = 25, 17.84

# ---------- captions ----------
def ts(t):
    t = max(0.0, t)
    return f"{int(t // 3600)}:{int(t % 3600 // 60):02d}:{t % 60:05.2f}"

HEAD = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 0
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Proxima Nova,72,&H00FFFFFF,&H00FFFFFF,&H A0000000,&H00000000,-1,0,0,0,100,100,0,0,1,3,0,5,90,90,0,0
Style: Hook,Proxima Nova,86,&H00FFFFFF,&H00FFFFFF,&H90000000,&H00000000,-1,0,0,0,100,100,0,0,1,4,0,5,70,70,0,0
Style: Punch,Proxima Nova,124,&H0066D9FF,&H0066D9FF,&H90000000,&H00000000,-1,0,0,0,100,100,1,0,1,4,0,5,60,60,0,0
Style: Big,Proxima Nova,210,&H00FFFFFF,&H00FFFFFF,&H80000000,&H00000000,-1,0,0,0,100,100,2,0,1,5,0,5,40,40,0,0

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""".replace("&H A0", "&HA0")

Y = 1400
def cap(s, e, text, style="Cap"):
    if style == "Punch":  # smooth ease-out scale, no overshoot
        fx = rf"{{\an5\pos(540,{Y - 20})\blur5\fad(220,160)\fscx86\fscy86\t(0,420,0.5,\fscx100\fscy100)}}"
    else:  # soft fade + small rise
        size = 86 if style == "Hook" else 72
        fx = rf"{{\an5\move(540,{Y + 18},540,{Y},0,260)\blur4\fad(180,120)}}"
    return f"Dialogue: 1,{ts(s)},{ts(e)},{style},,0,0,0,,{fx}{text}"

front = [
    cap(0.05, 1.06, "Ich habe mich hier", "Hook"),
    cap(2.00, 2.75, "gefühlt.", "Hook"),
    cap(3.02, 4.28, "Ich habe mich immer stets…"),
    cap(4.28, 5.00, "Es ist eher"),
    cap(5.00, 5.86, r"EINE\NFAMILIE", "Punch"),
    cap(5.88, 7.20, "So wird man hier aufgenommen"),
    cap(7.20, 8.16, "und ich habe mich"),
    cap(8.16, 9.18, "immer wohl gefühlt,"),
    cap(9.18, 10.10, "egal was war."),
    cap(10.16, 11.22, "Ich bin mit dem Ergebnis"),
    cap(11.22, 12.56, r"SUPER\NZUFRIEDEN", "Punch"),
    cap(12.56, 14.36, "und kann das alles hier"),
    cap(14.36, 16.76, "von vorne bis zum Schluss"),
    cap(16.76, DUR, r"NUR\NEMPFEHLEN", "Punch"),
]
# hook title rendered BEHIND the masked speaker (her hair overlaps it)
BIGFX = r"{\an5\pos(540,%d)\blur3\fad(320,260)\fscx90\fscy90\t(0,520,0.5,\fscx100\fscy100)}"
behind = [
    f"Dialogue: 0,{ts(1.06)},{ts(2.80)},Big,,0,0,0,,{BIGFX % 285}WIE ZU",
    f"Dialogue: 0,{ts(1.16)},{ts(2.80)},Big,,0,0,0,,{BIGFX % 468}HAUSE",
]
front_ass, behind_ass = os.path.join(W, "front.ass"), os.path.join(W, "behind.ass")
open(front_ass, "w", encoding="utf-8").write(HEAD + "\n".join(front) + "\n")
open(behind_ass, "w", encoding="utf-8").write(HEAD + "\n".join(behind) + "\n")

# ---------- picture ----------
def S_(a, b):  # smoothstep of T between a and b
    p = f"clip((T-{a})/({b}-{a}),0,1)"
    return f"({p}*{p}*(3-2*{p}))"

ZOOM = (f"if(lt(T,2.9),1+0.08*{S_(0,2.75)},"
        f"if(lt(T,7.6),1.035-0.035*{S_(5.4,7.4)},"
        f"if(lt(T,12.0),1+0.04*{S_(9.55,11.2)},"
        f"1.02+0.05*{S_(13.25,17.84)})))").replace("T", f"(on/{FPS})")

# (clip, start, duration, slide axis)
BROLL = [("b1", 2.40, 3.35, "y"), ("b2", 7.40, 2.50, "x"), ("b3", 11.20, 2.40, "y")]
TR = 0.35

args = [FF, "-y", "-v", "error", "-stats",
        "-i", SRC,
        "-framerate", str(FPS), "-i", os.path.join(W, "mask", "%04d.png"),
        "-i", os.path.join(W, "clips", "bg1.mp4"),
        "-i", os.path.join(W, "clips", "bg2.mp4")]
for c, *_ in BROLL:
    args += ["-i", os.path.join(W, "clips", f"{c}.mp4")]
CAP_B = 4 + len(BROLL)
args += ["-framerate", str(FPS), "-i", os.path.join(W, "cap_behind", "%04d.png"),
         "-framerate", str(FPS), "-i", os.path.join(W, "cap_front", "%04d.png")]

fc = [
    f"[0:v]fps={FPS},setsar=1,format=yuv420p,split[a][afg]",
    "[1:v]format=gray,scale=2160:3840,gblur=sigma=2.5[m]",
    "[afg]format=rgba[afg2]",
    "[afg2][m]alphamerge[fg]",
    "[2:v]scale=2160:3840,gblur=sigma=10,eq=brightness=-0.07:saturation=0.9,format=rgba[bg1]",
    "[a][bg1]overlay=eof_action=pass[c1]",
    "[c1]null[c2]",  # end section: original background kept
    f"[c2][{CAP_B}:v]overlay=eof_action=pass[c3]",
    "[c3][fg]overlay=format=auto,format=yuv420p[comp]",
    f"[comp]zoompan=z='{ZOOM}':x='iw/2-iw/zoom/2':y='(ih-ih/zoom)*0.35':d=1:s=1080x1920:fps={FPS},setsar=1[base]",
]
prev = "base"
for k, (c, st, d, ax) in enumerate(BROLL):
    i = 4 + k
    fc.append(f"[{i}:v]format=rgba,fade=t=in:st=0:d={TR}:alpha=1,fade=t=out:st={d - TR:.2f}:d={TR}:alpha=1,"
              f"setpts=PTS+{st}/TB[br{k}]")
    p = f"clip((t-{st})/{TR},0,1)"
    off = f"90*pow(1-{p},3)"  # ease-out slide
    xy = f"x='{off}':y=0" if ax == "x" else f"x=0:y='{off}'"
    fc.append(f"[{prev}][br{k}]overlay={xy}:eval=frame:eof_action=pass[o{k}]")
    prev = f"o{k}"
# opening defocus reveal, then captions on top
fc.append(f"[{prev}]split[pv][pb]")
fc.append("[pb]trim=0:0.4,gblur=sigma=28,format=rgba,fade=t=out:st=0:d=0.32:alpha=1[blr]")
fc.append(f"[pv][blr]overlay=eof_action=pass[opn]")
fc.append(f"[opn][{CAP_B + 1}:v]overlay=format=auto,format=yuv420p[vout]")

# ---------- sound ----------
A = os.path.join(W, "audio")
SFX = [  # file, time, volume
    ("thin_swoosh.mp3", 0.85, 0.30),   # hook title reveal
    ("simple_whoosh.mp3", 2.30, 0.32), # B-roll 1 in
    ("soft_pop.mp3", 5.00, 0.90),      # EINE FAMILIE
    ("simple_whoosh.mp3", 7.25, 0.28), # B-roll 2 in
    ("thin_swoosh.mp3", 11.05, 0.28),  # B-roll 3 in
    ("sparkle.mp3", 11.22, 0.22),      # SUPER ZUFRIEDEN
    ("minimal_pop.mp3", 16.76, 0.28),  # NUR EMPFEHLEN
]
n0 = 4 + len(BROLL) + 2
fc.append(f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,highpass=f=80,"
          f"acompressor=threshold=-20dB:ratio=2.5:attack=5:release=90,loudnorm=I=-14:TP=-1.5:LRA=9,"
          f"aresample=48000[voice]")
mix = ["[voice]"]
for k, (f, t, v) in enumerate(SFX):
    args += ["-i", os.path.join(A, f)]
    ms = int(t * 1000)
    fc.append(f"[{n0 + k}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={v},adelay={ms}|{ms}[s{k}]")
    mix.append(f"[s{k}]")
if not NO_MUSIC:
    args += ["-ss", "14.0", "-i", os.path.join(A, "music_house.mp3")]
    fc.append(f"[{n0 + len(SFX)}:a]aformat=sample_rates=48000:channel_layouts=stereo,atrim=0:{DUR},"
              f"volume=0.14,afade=t=in:d=0.3,afade=t=out:st={DUR - 0.8:.2f}:d=0.8[mus]")
    mix.append("[mus]")
fc.append(f"{''.join(mix)}amix=inputs={len(mix)}:normalize=0:duration=first,alimiter=limit=0.95[aout]")

args += ["-filter_complex", ";".join(fc), "-map", "[vout]", "-map", "[aout]",
         "-c:v", "libx264", "-preset", "veryfast" if PREVIEW else "slow", "-crf", "26" if PREVIEW else "17",
         "-profile:v", "high", "-pix_fmt", "yuv420p", "-r", str(FPS),
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", str(DUR), OUT]
subprocess.run(args, check=True)
