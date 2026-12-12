"""Promo LiveLah AI Studio (P.E.S.TA) versi REALISTIK: rakaman telefon, grade filem hangat (LUT),
goyang handheld, cut laju, SFX, freeze-frame, kad punchline, CTA "klik button / link di komen".
Guna: python tools/lut.py tools/filem-hangat.cube && python tools/cantum.py  -> video/LiveLah-v1.mp4 (+ -kecil)
"""
import subprocess, os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
OUT = os.path.join(ROOT, "video", "LiveLah-v1.mp4")
SEG = "klip/seg"; os.makedirs(SEG, exist_ok=True)
WM = "delogo=x=855:y=1695:w=95:h=90"          # tanda air ✦ LiveLah
FONT = "C:/Windows/Fonts/Montserrat-Black.ttf"

# Grade "filem hangat" + rupa kamera telefon (dipakai sebelum sari kata/overlay)
GRADE = ("lut3d=tools/filem-hangat.cube,eq=gamma=0.98,chromashift=cbh=1:crh=-1,"
         "unsharp=5:5:-0.3,vignette=PI/5,noise=alls=7:allf=t+u")
# goyang tangan halus: zoom 1.04 + gabungan dua sin
HANDHELD = ("scale=1124:1998,crop=1080:1920:x='22+5*sin(t*2.1)+3*sin(t*5.3)':"
            "y='39+5*cos(t*1.7)+3*sin(t*4.1)'")

# Shot: (jenis, sumber, mula, tamat, laju, gegar(a,b) relatif shot atau None)
#  "V" = video, "F" = freeze-frame (sumber, masa, tempoh, teks), "K" = kad hitam (tempoh, [baris])
SHOT = [
 ("V", "klip/K1.mp4", 0.0, 3.6, 1.0, None),            # P: "korang tengok perfume ni" / "okey cut"
 ("V", "klip/K1.mp4", 3.6, 7.5, 1.3, None),            # ring light, kucing, muka penat
 ("F", "klip/K1.mp4", 7.4, 0.9, "TAKE\\NKE-27!"),
 ("V", "klip/K1.mp4", 7.6, 12.4, 1.0, (3.4, 4.2)),     # take lagi: rugi kalau tak beli x2
 ("V", "klip/K2.mp4", 0.0, 9.6, 1.4, None),            # E: dapur malam, telefon senyap, bil
 ("V", "klip/K2.mp4", 9.6, 15.0, 1.0, None),           # "Orang lain boleh post hari-hari..."
 ("K", 2.2, ["Masalah bukan kau...", "...cara kau buat video."]),
 ("V", "klip/K3.mp4", 0.0, 8.0, 1.25, None),           # S: buka AI Studio, snap gambar, tekan
 ("V", "klip/K3.mp4", 10.2, 15.0, 1.0, None),          # "Eh upload gambar je? AI siapkan video..."
 ("V", "klip/K4.mp4", 0.0, 8.45, 1.15, None),          # T: notifikasi, confetti, parcel
 ("V", "klip/K4.mp4", 8.46, 14.0, 1.0, None),          # "RM39 je sebulan, video unlimited! Klik link..."
 ("V", "klip/K4.mp4", 14.0, 15.0, 0.5, None),          # A: slow-mo senyum + CTA
]
CTA_SHOT, CTA_AT = 10, 4.3

# SFX: (fail, indeks shot, ofset dalam shot keluaran, gain dB)
SFX = [
 ("sfx_whoosh", 1, 0.0, -8), ("error", 1, 1.0, -8),
 ("slip", 2, 0.0, 0), ("huh", 2, 0.1, 0),
 ("sfx_whoosh", 3, 0.0, -8), ("error", 3, 3.4, -10),
 ("cricket", 4, 0.0, -8), ("cricket", 6, 0.0, -2),
 ("whoosh-cine", 7, 0.0, -8), ("sfx_ding", 7, 3.2, -6), ("sfx_ding", 8, 2.2, -6), ("wow", 8, 3.6, -12),
 ("sfx_ding", 9, 1.7, -4), ("sfx_ding", 9, 2.3, -6), ("yay", 9, 3.5, -8), ("punch", 9, 5.3, -8),
 ("sfx_whoosh", 10, 0.0, -8), ("impact", 10, 4.3, -6), ("sfx_ding", 11, 0.2, -6),
]

# Sari kata: (indeks shot, mula, tamat, teks)
SUB = [
 (0, 2.0, 3.5, r"Okey, {\c&H00D6FF&}CUT!{\c&HFFFFFF&} Fokus balik..."),
 (3, 0.0, 2.6, r"Korang tengok perfume ni, wangi sangat..."),
 (3, 2.7, 4.8, r"Rugi kalau tak beli... {\c&H00D6FF&}RUGI KALAU..."),
 (4, 0.5, 6.5, r"{\c&H00D6FF&}3 JAM{\c&HFFFFFF&} rakam. {\c&H00D6FF&}0{\c&HFFFFFF&} order."),
 (5, 0.7, 3.2, r"Orang lain boleh post {\c&H00D6FF&}HARI-HARI..."),
 (5, 3.3, 5.3, r"Aku ni {\c&H00D6FF&}BILA?"),
 (7, 0.4, 3.0, r"Buka {\c&H00D6FF&}LIVELAH AI STUDIO"),
 (7, 3.1, 6.3, r"Snap gambar produk {\c&H00D6FF&}SEKALI"),
 (8, 0.0, 1.9, r"Eh... upload gambar {\c&H00D6FF&}JE?"),
 (8, 2.1, 3.5, r"AI siapkan {\c&H00D6FF&}VIDEO,"),
 (8, 3.5, 4.8, r"siap suara {\c&H00D6FF&}BAHASA MELAYU!"),
 (9, 1.6, 4.2, r"Ting! Ting! {\c&H00D6FF&}ORDER MASUK!"),
 (9, 4.3, 7.3, r"Post auto ke {\c&H00D6FF&}5 PLATFORM"),
 (10, 0.3, 2.6, r"{\c&H00D6FF&}RM39{\c&HFFFFFF&} je sebulan,"),
 (10, 2.8, 4.2, r"video {\c&H00D6FF&}UNLIMITED!"),
]

def run(c): subprocess.run(c, check=True)
AENC = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
VENC = ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30"]
PUNCH = ("scale=w='1080*(1+0.06*max(0,1-t/0.3))':h=-2:eval=frame,crop=1080:1920,"
         "fade=t=in:st=0:d=0.12:color=white")

def gegar(a, b):
    e = f"between(t,{a},{b})"
    return (f"crop=1020:1813:x='30+26*sin(t*90)*{e}':y='53+26*cos(t*77)*{e}',scale=1080:1920")

def dur(src):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                       capture_output=True, text=True)
    return float(r.stdout.strip())

segs, mula = [], []
t = 0.0
for i, s in enumerate(SHOT):
    out = f"{SEG}/{i:02d}.mp4"
    if s[0] == "V":
        _, src, a, b, sp, gg = s
        b = min(b, dur(src) - 0.05)
        vf = [WM, "scale=1080:1920", f"setpts=PTS/{sp}" if sp != 1 else "null", HANDHELD, PUNCH]
        if gg: vf.append(gegar(*gg))
        vf.append(GRADE)
        af = f"atempo={sp}" if sp != 1 else "anull"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", src,
             "-vf", ",".join(vf), "-af", af, *VENC, *AENC, out])
        d = (b - a) / sp
    elif s[0] == "F":
        _, src, at, d, txt = s
        png = f"{SEG}/{i:02d}.png"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(at), "-i", src, "-frames:v", "1", "-vf", WM, png])
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(d), "-i", png,
             "-f", "lavfi", "-t", str(d), "-i", "anullsrc=r=48000:cl=stereo",
             "-vf", "scale=1080:1920,zoompan=z='1.0+0.15*on/25':d=1:s=1080x1920:fps=30,"
                    "eq=saturation=0.35:contrast=1.15," + GRADE,
             *VENC, *AENC, "-shortest", out])
        SUB.append((i, 0.0, d, "{\\an5\\fs110\\c&H00D6FF&\\3c&H000000&\\bord10}" + txt))
    else:
        _, d, lines = s
        im = Image.new("RGB", (1080, 1920), "black"); dr = ImageDraw.Draw(im)
        f = ImageFont.truetype(FONT, 80); y = 820
        for k, l in enumerate(lines):
            w = dr.textlength(l, font=f)
            dr.text(((1080 - w) / 2, y), l, font=f, fill=(255, 214, 0) if k else (255, 255, 255)); y += 140
        png = f"{SEG}/{i:02d}.png"; im.save(png)
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(d), "-i", png,
             "-f", "lavfi", "-t", str(d), "-i", "anullsrc=r=48000:cl=stereo",
             "-vf", f"fade=t=in:st=0:d=0.25,fade=t=out:st={d-0.25}:d=0.25,noise=alls=6:allf=t+u",
             *VENC, *AENC, "-shortest", out])
    segs.append(out); mula.append(t); t += d
TOTAL = t

def ts(x):
    return f"0:{int(x // 60):02d}:{x % 60:05.2f}"

ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Montserrat Black,80,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,8,3,2,90,160,640,1
Style: Hook,Montserrat Black,104,&H00FFFFFF,&H00FFFFFF,&H00501E6E,&H64000000,-1,0,0,0,100,100,0,0,1,10,4,8,60,60,250,1
Style: News,Montserrat Black,46,&H00FFFFFF,&H00FFFFFF,&H001A1ACC,&H001A1ACC,-1,0,0,0,100,100,0,0,3,18,0,8,0,0,240,1
Style: Mid,Montserrat Black,110,&H0000D6FF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,10,4,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ass += r"Dialogue: 2,0:00:00.00,0:00:02.00,Hook,,0,0,0,,{\fad(0,200)\t(0,150,\fscx120\fscy120)\t(150,300,\fscx100\fscy100)}3 JAM RAKAM,\N{\c&H00D6FF&}0 VIDEO SIAP!" + "\n"
for i, a, b, txt in SUB:
    style = "Mid" if txt.startswith("{\\an5") else "Sub"
    ass += f"Dialogue: 1,{ts(mula[i] + a)},{ts(mula[i] + b)},{style},,0,0,0,,{txt}\n"
open("klip/subs.ass", "w", encoding="utf-8").write(ass)

with open(f"{SEG}/list.txt", "w") as f:
    for s in segs: f.write(f"file '{os.path.basename(s)}'\n")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{SEG}/list.txt", "-c", "copy", "klip/gabung.mp4"])

# campur SFX + overlay sari kata + CTA klik button / link di komen
ins = ["-i", "klip/gabung.mp4", "-loop", "1", "-i", "tools/cta.png"]
fc, labels = [], []
for n, (f, i, off, g) in enumerate(SFX):
    ins += ["-i", f"sfx/{f}.mp3"]
    ms = int((mula[i] + off) * 1000)
    fc.append(f"[{n+2}:a]volume={g}dB,adelay={ms}|{ms}[s{n}]"); labels.append(f"[s{n}]")
fc.append(f"[0:a]volume=-2dB[a0]")
fc.append(f"[a0]{''.join(labels)}amix=inputs={len(labels)+1}:normalize=0,alimiter=limit=0.95[a]")
cs = mula[CTA_SHOT] + CTA_AT  # CTA masa dia sebut 'klik link'
fc.append("[0:v]subtitles=klip/subs.ass[s]")
fc.append("[1:v]format=rgba,scale=860:-1[b]")
fc.append(f"[s][b]overlay=x=110:y='1180+18*sin(2*PI*(t-{cs})*2.5)':enable='gte(t,{cs})'[v]")
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
     "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-crf", "20", "-maxrate", "4200k", "-bufsize", "8400k", "-preset", "slow", "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT])
run(["ffmpeg", "-v", "error", "-y", "-i", OUT, "-c:v", "libx264", "-crf", "26", "-preset", "medium",
     "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT.replace(".mp4", "-kecil.mp4")])
print("siap", OUT, round(TOTAL, 2), "s", [round(m, 2) for m in mula])
