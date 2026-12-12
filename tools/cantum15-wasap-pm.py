"""Wasap 15 s v2-ori — warna/lighting dipadan dengan gambar rujukan pasar malam (ref-lut/pasarmalam.webp). — Quick Reply WhatsApp Business (Mod Super Realistik avatar-realistik: klip phone murah LiveLah, watak senyap, tiada grade) (tiada aksi melampau, watak tak bercakap).
KA (gerai malam, LiveLah) + K3 (dapur pagi), VO Pakya, grade filem hangat lembut, sari kata, CTA KOMEN AI.
Guna: python tools/ov.py && python tools/cantum15.py  -> video/Wasap-15s-v3-pasarmalam.mp4 (+ -kecil)
"""
import subprocess, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
OUT = os.path.join(ROOT, "video", "Wasap-15s-v3-pasarmalam.mp4")
SEG = "klip/segWp"; os.makedirs(SEG, exist_ok=True); os.makedirs("video", exist_ok=True)
WM = "delogo=x=855:y=1695:w=95:h=90"
VO = "VO-wasap-take1.mp3"
VOSP = 1.08  # VO dipercepat sedikit
GRADE = ("lut3d=tools/filem-hangat.cube,eq=gamma=0.99,chromashift=cbh=1:crh=-1,"
         "unsharp=5:5:-0.25,vignette=PI/6,noise=alls=5:allf=t+u")
HANDHELD = ("scale=1112:1977,crop=1080:1920:x='16+3*sin(t*1.9)+2*sin(t*4.7)':"
            "y='28+3*cos(t*1.5)+2*sin(t*3.9)'")

# (sumber, mula, tamat) — diisi selepas semak KA
SHOT = [  # guna klip phone-murah sedia ada (LiveLah sedang beratur/gagal)
 ("klip/KA2.mp4", 0.0, 4.2),   # malam: bungkus balang, sibuk
 ("klip/KB.mp4", 0.0, 2.9),    # rumah: taip (ChatGPT tulis jawapan)
 ("klip/KB.mp4", 6.6, 8.6),    # rumah: tengok phone, senyum (simpan Quick Reply)
 ("klip/KA.mp4", 7.0, 9.95),    # malam: tengok phone di gerai (taip /, hantar)
 ("klip/KA.mp4", 1.5, 4.6),    # malam: serah balang ke customer
]
# Sari kata (masa VO asal; dibahagi VOSP)
VOSUB = [
 (3.44, 4.68, "Tangan tengah *sibuk...*"),
 (4.68, 6.60, "Suruh *CHATGPT* tulis"), (6.60, 7.82, "satu *jawapan lengkap,*"),
 (7.82, 9.02, "simpan dalam"), (9.02, 10.14, "*QUICK REPLY* WhatsApp Business."),
 (10.14, 11.50, "Customer tanya,"), (11.50, 13.58, "taip */* terus *HANTAR.*"),
 (13.58, 14.80, "*Komen WASAP,*"), (14.80, 16.40, "Pakya bagi *caranya.*"),
]
VOSUB = [(x / VOSP, y / VOSP, z) for x, y, z in VOSUB]
CTA_T = 13.5 / VOSP

def run(c): subprocess.run(c, check=True)
AENC = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
VENC = ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "25"]

segs, mula, t = [], [], 0.0
for i, (src, a, b) in enumerate(SHOT):
    out = f"{SEG}/{i:02d}.mp4"
    run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", src,
         "-vf", ",".join([WM, "scale=1080:1920", "lut3d=tools/pm-" + os.path.basename(src)[:-4] + ".cube"]), "-af", "volume=-20dB", *VENC, *AENC, out])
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
ass += r"Dialogue: 2,0:00:00.00,0:00:03.00,Hook,,0,0,0,,{\fad(0,200)}CUSTOMER ASYIK\N{\c&H00D6FF&}TANYA HARGA?" + "\n"
for a, b, txt in VOSUB:
    ass += f"Dialogue: 1,{ts(a)},{ts(b)},Sub,,0,0,0,,{kuning(txt)}\n"
open(f"{SEG}/subs.ass", "w", encoding="utf-8").write(ass)

with open(f"{SEG}/list.txt", "w") as f:
    for s in segs: f.write(f"file '{os.path.basename(s)}'\n")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{SEG}/list.txt", "-c", "copy", f"{SEG}/gabung.mp4"])

fc = [
 f"[1:a]atempo={VOSP},volume=1.5dB[vo]",
 f"[3:a]volume=-12dB,adelay={int(mula[2]*1000)}|{int(mula[2]*1000)}[w]",
 f"[4:a]volume=-10dB,adelay={int(CTA_T*1000)}|{int(CTA_T*1000)}[d]",
 "[0:a][vo][w][d]amix=inputs=4:normalize=0,alimiter=limit=0.95[a]",
 f"[0:v]subtitles={SEG}/subs.ass[s]",
 "[2:v]format=rgba,scale=860:-1[c]",
 f"[s][c]overlay=x=110:y='820+12*sin(2*PI*(t-{CTA_T})*2)':enable='gte(t,{CTA_T})'[v]",
]
run(["ffmpeg", "-v", "error", "-y", "-i", f"{SEG}/gabung.mp4", "-i", VO, "-loop", "1", "-i", "tools/ov/cta-wasap.png",
     "-i", "sfx/sfx_whoosh.mp3", "-i", "sfx/sfx_ding.mp3",
     "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]", "-t", f"{TOTAL:.3f}",
     "-c:v", "libx264", "-crf", "21", "-maxrate", "4000k", "-bufsize", "8000k", "-preset", "slow",
     "-pix_fmt", "yuv420p", "-r", "25", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT])
run(["ffmpeg", "-v", "error", "-y", "-i", OUT, "-c:v", "libx264", "-crf", "26", "-preset", "medium",
     "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT.replace(".mp4", "-kecil.mp4")])
print("siap", OUT, round(TOTAL, 2), [round(m, 2) for m in mula])
