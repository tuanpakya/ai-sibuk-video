"""AI Sibuk v3 — 15 s, rupa rakaman PHONE MURAH (resolusi rendah, kabur sikit, highlight pecah, noise, mampatan) (tiada aksi melampau, watak tak bercakap).
KA (gerai malam, LiveLah) + K3 (dapur pagi), VO Pakya, grade filem hangat lembut, sari kata, CTA KOMEN AI.
Guna: python tools/ov.py && python tools/cantum15.py  -> video/AISibuk-15s-v3.mp4 (+ -kecil)
"""
import subprocess, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
OUT = os.path.join(ROOT, "video", "AISibuk-15s-v3.mp4")
SEG = "klip/seg15m"; os.makedirs(SEG, exist_ok=True); os.makedirs("video", exist_ok=True)
WM = "delogo=x=855:y=1695:w=95:h=90"
VO = "VO-15s-take1.mp3"
GRADE = ("lut3d=tools/filem-hangat.cube,eq=gamma=0.99,chromashift=cbh=1:crh=-1,"
         "unsharp=5:5:-0.25,vignette=PI/6,noise=alls=5:allf=t+u")
HANDHELD = ("scale=1112:1977,crop=1080:1920:x='16+3*sin(t*1.9)+2*sin(t*4.7)':"
            "y='28+3*cos(t*1.5)+2*sin(t*3.9)'")

# (sumber, mula, tamat) — diisi selepas semak KA
SHOT = [
 ("klip/KA.mp4", 1.5, 4.1),    # layan pelanggan
 ("klip/KA.mp4", 5.8, 8.8),    # lap peluh, tengok phone, mengeluh
 ("klip/K3.mp4", 2.6, 5.6),    # taip (Claude tulis skrip)
 ("klip/K3.mp4", 5.0, 7.0),    # snap gambar balang (ChatGPT kemas gambar)
 ("klip/K3.mp4", 10.0, 11.8),  # tengok phone, kagum (LiveLah siapkan video)
 ("klip/K3.mp4", 12.0, 15.0),  # senyum, kopi (CTA)
]
# Sari kata (masa VO): *kata* = kuning
VOSUB = [
 (2.60, 4.00, "Siang jaga *gerai,*"), (4.12, 5.30, "malam dah *penat.*"),
 (5.74, 7.20, "Sekarang guna *AI JAA.*"), (7.52, 8.70, "*CLAUDE* tulis skrip,"),
 (8.84, 10.50, "*CHATGPT* kemas gambar,"), (10.70, 12.20, "*LIVELAH* siapkan video."),
 (12.46, 13.30, "*Komen AI,*"), (13.42, 14.80, "Pakya bagi *caranya.*"),
]
CTA_T = 12.3

def run(c): subprocess.run(c, check=True)
AENC = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
VENC = ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30"]

# --- rantai phone murah ---
NIGHT = {"klip/KA.mp4"}
def pass1(src, a, b, out, mid):
    wb = "colorbalance=gs=0.04:bs=-0.05:rm=0.02" if src in NIGHT else "colorbalance=bs=0.04:rs=-0.03:gm=0.01"
    shake = ("scale=1124:1998,crop=1080:1920:x='22+6*sin(t*2.1)+3*sin(t*5.3)+2*sin(t*13)':"
             "y='39+6*cos(t*1.7)+3*sin(t*4.1)+2*cos(t*11)'")
    F = f"(max(0,1-T/0.35)+0.85*exp(-pow((T-{mid})/0.18,2)))"
    fc = (f"[0:v]{WM},scale=1080:1920,{shake},scale=432:768:flags=bilinear,fps=24,tmix=frames=2,"
          f"hqdn3d=7:7:9:9,eq=contrast=1.12:saturation=0.82:gamma=0.92,"
          f"curves=all='0/0 0.6/0.68 0.85/1 1/1',{wb},"
          f"eq=brightness='0.025*sin(t*1.3)':eval=frame,format=gbrp,split=3[p][q][h];[q]gblur=sigma=3[qb];[h]curves=all='0/0 0.75/0 1/1',gblur=sigma=14[hb];"
          f"[p][qb]blend=all_expr='A*(1-min(1,0.18+{F}))+B*min(1,0.18+{F})'[f];[f][hb]blend=all_mode=screen:all_opacity=0.45,format=yuv420p[v]")
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", src, "-filter_complex", fc,
         "-map", "[v]", "-map", "0:a", "-af", "volume=-20dB", "-c:v", "libx264", "-b:v", "650k", "-preset", "veryfast",
         "-pix_fmt", "yuv420p", *AENC, out])

def pass2(src, out):
    run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf",
         "scale=1080:1920:flags=bilinear,unsharp=5:5:0.7,noise=c0s=16:c1s=8:allf=t,fps=30",
         *VENC, "-c:a", "copy", out])

segs, mula, t = [], [], 0.0
for i, (src, a, b) in enumerate(SHOT):
    lo, out = f"{SEG}/{i:02d}-lo.mp4", f"{SEG}/{i:02d}.mp4"
    pass1(src, a, b, lo, round((b - a) * 0.6, 2))
    pass2(lo, out)
    segs.append(out); mula.append(t); t += b - a
TOTAL = max(t, 15.0)

def ts(x): return f"0:{int(x // 60):02d}:{x % 60:05.2f}"
def kuning(s): return re.sub(r"\*(.+?)\*", r"{\\c&H00D6FF&}\1{\\c&HFFFFFF&}", s)
ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Montserrat Black,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,8,3,2,90,160,560,1
Style: Hook,Montserrat Black,100,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,10,4,8,60,60,260,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ass += r"Dialogue: 2,0:00:00.00,0:00:02.50,Hook,,0,0,0,,{\fad(0,200)}TAK SEMPAT RAKAM?\N{\c&H00D6FF&}GUNA AI JAA!" + "\n"
for a, b, txt in VOSUB:
    ass += f"Dialogue: 1,{ts(a)},{ts(b)},Sub,,0,0,0,,{kuning(txt)}\n"
open(f"{SEG}/subs.ass", "w", encoding="utf-8").write(ass)

with open(f"{SEG}/list.txt", "w") as f:
    for s in segs: f.write(f"file '{os.path.basename(s)}'\n")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{SEG}/list.txt", "-c", "copy", f"{SEG}/gabung.mp4"])

fc = [
 "[1:a]volume=1.5dB[vo]",
 f"[3:a]volume=-12dB,adelay={int(mula[2]*1000)}|{int(mula[2]*1000)}[w]",
 f"[4:a]volume=-10dB,adelay={int(CTA_T*1000)}|{int(CTA_T*1000)}[d]",
 "[0:a][vo][w][d]amix=inputs=4:normalize=0,alimiter=limit=0.95[a]",
 f"[0:v]subtitles={SEG}/subs.ass[s]",
 "[2:v]format=rgba,scale=860:-1[c]",
 f"[s][c]overlay=x=110:y='820+12*sin(2*PI*(t-{CTA_T})*2)':enable='gte(t,{CTA_T})'[v]",
]
run(["ffmpeg", "-v", "error", "-y", "-i", f"{SEG}/gabung.mp4", "-i", VO, "-loop", "1", "-i", "tools/ov/cta-komen.png",
     "-i", "sfx/sfx_whoosh.mp3", "-i", "sfx/sfx_ding.mp3",
     "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-t", f"{TOTAL:.3f}",
     "-c:v", "libx264", "-crf", "21", "-maxrate", "4000k", "-bufsize", "8000k", "-preset", "slow",
     "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT])
run(["ffmpeg", "-v", "error", "-y", "-i", OUT, "-c:v", "libx264", "-crf", "26", "-preset", "medium",
     "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT.replace(".mp4", "-kecil.mp4")])
print("siap", OUT, round(TOTAL, 2), [round(m, 2) for m in mula])
