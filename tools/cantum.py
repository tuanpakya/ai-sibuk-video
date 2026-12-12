"""AI Sibuk ("Tauke, tak sempat rakam video TikTok? Guna AI jaa") — avatar-realistik + RESCT.
Klip LiveLah K1-K5 (rakaman telefon), grade filem hangat, goyang handheld, VO Pakya (3 bahagian),
kad LANGKAH 1-4 (Codex), sari kata 2-4 perkataan, SFX, CTA "KOMEN AI" + profil TikTok.
Guna: python tools/ov.py && python tools/cantum.py  -> video/AISibuk-v1.mp4 (+ -kecil)
"""
import subprocess, os, re
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); os.chdir(ROOT)
OUT = os.path.join(ROOT, "video", "AISibuk-v1.mp4")
SEG = "klip/seg"; os.makedirs(SEG, exist_ok=True); os.makedirs("video", exist_ok=True)
WM = "delogo=x=855:y=1695:w=95:h=90"          # tanda air ✦ LiveLah
FONT = "C:/Windows/Fonts/Montserrat-Black.ttf"
VO = "VO-aisibuk-take1.mp3"

GRADE = ("lut3d=tools/filem-hangat.cube,eq=gamma=0.98,chromashift=cbh=1:crh=-1,"
         "unsharp=5:5:-0.3,vignette=PI/5,noise=alls=7:allf=t+u")
HANDHELD = ("scale=1124:1998,crop=1080:1920:x='22+5*sin(t*2.1)+3*sin(t*5.3)':"
            "y='39+5*cos(t*1.7)+3*sin(t*4.1)'")

# ("V", sumber, mula, tamat, laju, gain audio klip dB) | ("K", tempoh, [baris])
SHOT = [
 ("V", "klip/K1.mp4", 0.0, 3.0, 1.0, -14),   # 0 hook: gerai kecoh
 ("V", "klip/K1.mp4", 2.0, 4.0, 1.0, -14),   # 1 phone jatuh
 ("V", "klip/K1.mp4", 4.0, 7.0, 1.2, -14),   # 2 juggle balang, mengeluh
 ("V", "klip/K2.mp4", 0.3, 2.0, 1.0, -16),   # 3 malam: pasang tripod
 ("V", "klip/K2.mp4", 2.0, 5.0, 1.4, -16),   # 4 take ulang-ulang
 ("V", "klip/K2.mp4", 8.6, 10.6, 1.0, -16),  # 5 tertidoq
 ("K", 2.2, ["Masalah bukan hang malas...", "...hang TAKDAK MASA."]),  # 6
 ("V", "klip/K3.mp4", 0.0, 3.0, 1.0, -16),   # 7 pagi tenang: "sekarang macam-macam AI"
 ("V", "klip/K3.mp4", 10.0, 12.2, 1.0, -16), # 8 tengok phone, kagum
 ("V", "klip/K3.mp4", 3.0, 5.2, 1.0, -16),   # 9 LANGKAH 1: taip
 ("V", "klip/K3.mp4", 12.2, 15.0, 1.0, -16), # 10 senyum
 ("V", "klip/K3.mp4", 5.0, 8.0, 1.0, -16),   # 11 LANGKAH 2: snap gambar balang
 ("V", "klip/K3.mp4", 8.0, 10.0, 1.0, -16),  # 12 balang close-up
 ("V", "klip/K2.mp4", 12.0, 15.0, 1.0, -18), # 13 thumbs up dengan balang
 ("V", "klip/K4.mp4", 2.5, 8.0, 1.0, -16),   # 14 LANGKAH 3: customer tunjuk video
 ("V", "klip/K4.mp4", 0.0, 2.5, 1.0, -16),   # 15 notifikasi phone
 ("V", "klip/K4.mp4", 8.0, 10.5, 1.0, -16),  # 16 LANGKAH 4: thumbs up
 ("V", "klip/K4.mp4", 10.5, 13.5, 1.0, -16), # 17 isteri tepuk bahu
 ("V", "klip/K5.mp4", 0.0, 2.0, 1.0, -16),   # 18 tip: pasang phone rakam sendiri
 ("V", "klip/K5.mp4", 2.0, 7.0, 1.0, -16),   # 19 selfie cakap
 ("V", "klip/K5.mp4", 11.0, 14.0, 1.0, -16), # 20 selfie
 ("V", "klip/K4.mp4", 13.6, 15.0, 1.0, -2),  # 21 "Alhamdulillah, laku keras saya" (dialog)
 ("V", "klip/K5.mp4", 5.0, 9.0, 1.0, -18),   # 22 CTA: produk close-up
 ("V", "klip/K1.mp4", 11.0, 15.0, 1.0, -18), # 23 tunjuk balang
 ("V", "klip/K5.mp4", 13.0, 15.0, 1.0, -18), # 24 senyum
]
# VO dipotong 3 bahagian: (mula, tamat dalam fail VO, shot sauh, ofset dalam shot)
VOPART = [(0.0, 12.30, 0, 0.0), (12.50, 54.70, 7, 0.15), (54.70, 63.36, 22, 0.10)]

# Sari kata ikut VO (masa fail VO). *kata* = kuning.
VOSUB = [
 (0.00, 2.23, "Tauke, tak sempat rakam *video TikTok?*"),
 (2.74, 3.92, "Guna *AI JAA!*"),
 (4.86, 8.26, "Siang dok jaga gerai, malam baru nak rakam..."),
 (8.48, 11.82, "ulang-ulang, last-last *TERTIDOQ.* Esok pun sama."),
 (12.72, 14.94, "Sekarang *macam-macam AI* ada."),
 (15.28, 16.78, "Pakya tunjuk *4 LANGKAH.*"),
 (17.46, 19.42, "Langkah satu, buka *CLAUDE.*"),
 (19.84, 23.50, "Suruh dia tulis *skrip video 30 saat,* siap *caption* sekali."),
 (24.12, 27.06, "Langkah dua, *snap gambar produk* guna phone."),
 (27.06, 31.52, "Upload dalam *CHATGPT,* suruh kemaskan jadi macam *gambar studio.*"),
 (32.14, 35.96, "Langkah tiga, masukkan dalam *LIVELAH AI STUDIO.*"),
 (36.60, 39.82, "AI siapkan *video promo,* siap *suara BM.*"),
 (40.26, 42.04, "Langkah empat, tekan *POST.*"),
 (42.46, 45.54, "Terus naik *TikTok, Facebook, Instagram* sekali gus."),
 (46.16, 47.66, "Tapi *ramai tak tau...*"),
 (47.98, 49.84, "jangan *100% AI.*"),
 (50.38, 52.44, "Seminggu sekali, *rakam muka sendiri.*"),
 (52.82, 54.24, "Baru customer *kenal hang.*"),
 (54.96, 58.36, "*Komen AI,* Pakya bagi *senarai tool + prompt penuh.*"),
 (58.64, 61.06, "Share kat kawan yang asyik kata *takdak masa,*"),
 (61.32, 63.14, "pastu *follow Zakaria Ghazali.*"),
]
# Sari kata dialog klip: (shot, mula, tamat, teks)
SUB = [(21, 0.1, 1.4, r"Alhamdulillah, {\c&H00D6FF&}laku keras!")]

def run(c): subprocess.run(c, check=True)
AENC = ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2"]
VENC = ["-c:v", "libx264", "-crf", "18", "-preset", "medium", "-pix_fmt", "yuv420p", "-r", "30"]
PUNCH = ("scale=w='1080*(1+0.06*max(0,1-t/0.3))':h=-2:eval=frame,crop=1080:1920,"
         "fade=t=in:st=0:d=0.12:color=white")

def dur(src):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", src],
                       capture_output=True, text=True)
    return float(r.stdout.strip())

segs, mula, t = [], [], 0.0
for i, s in enumerate(SHOT):
    out = f"{SEG}/{i:02d}.mp4"
    if s[0] == "V":
        _, src, a, b, sp, g = s
        b = min(b, dur(src) - 0.05)
        vf = [WM, "scale=1080:1920", f"setpts=PTS/{sp}" if sp != 1 else "null", HANDHELD, PUNCH, GRADE]
        af = (f"atempo={sp}," if sp != 1 else "") + f"volume={g}dB"
        run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", src,
             "-vf", ",".join(vf), "-af", af, *VENC, *AENC, out])
        d = (b - a) / sp
    else:
        _, d, lines = s
        im = Image.new("RGB", (1080, 1920), "black"); dr = ImageDraw.Draw(im)
        f = ImageFont.truetype(FONT, 58); y = 820
        for k, l in enumerate(lines):
            w = dr.textlength(l, font=f)
            dr.text(((1080 - w) / 2, y), l, font=f, fill=(255, 214, 0) if k else (255, 255, 255)); y += 140
        png = f"{SEG}/{i:02d}.png"; im.save(png)
        run(["ffmpeg", "-v", "error", "-y", "-loop", "1", "-t", str(d), "-i", png,
             "-f", "lavfi", "-t", str(d), "-i", "anullsrc=r=48000:cl=stereo",
             "-vf", f"fade=t=in:st=0:d=0.25,fade=t=out:st={d-0.25}:d=0.25,noise=alls=6:allf=t+u",
             *VENC, *AENC, "-shortest", out])
    segs.append(out); mula.append(t); t += d

# masa VO -> masa video
VOFF = [(a, b, mula[sh] + o - a) for a, b, sh, o in VOPART]
def vt(x):
    for a, b, off in VOFF:
        if a <= x <= b + 0.01: return x + off
    raise ValueError(x)
TOTAL = max(t, VOFF[-1][1] + VOFF[-1][2] + 0.8)

def ts(x): return f"0:{int(x // 60):02d}:{x % 60:05.2f}"
def kuning(s): return re.sub(r"\*(.+?)\*", r"{\\c&H00D6FF&}\1{\\c&HFFFFFF&}", s)

ass = """[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Sub,Montserrat Black,76,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,8,3,2,90,160,560,1
Style: Hook,Montserrat Black,108,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,11,4,8,60,60,260,1
Style: Mid,Montserrat Black,120,&H0000D6FF,&H00FFFFFF,&H00000000,&H64000000,-1,0,0,0,100,100,0,0,1,11,4,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
ass += (r"Dialogue: 2,0:00:00.00,0:00:02.90,Hook,,0,0,0,,{\fad(0,200)\t(0,150,\fscx118\fscy118)\t(150,300,\fscx100\fscy100)}"
        r"TAK SEMPAT RAKAM?\N{\c&H00D6FF&}GUNA AI JAA!" + "\n")
ass += f"Dialogue: 2,{ts(mula[4]+0.3)},{ts(mula[4]+1.6)},Mid,,0,0,0,,{{\\fad(80,120)}}TAKE KE-15!\n"
ass += f"Dialogue: 2,{ts(mula[5]+0.2)},{ts(mula[6])},Mid,,0,0,0,,{{\\fad(80,120)}}ZZZ...\n"
# sari kata VO: pecah 2-4 perkataan, masa ikut bilangan huruf
for a, b, txt in VOSUB:
    if a < 2.9: continue  # hook sudah ada teks besar
    words = txt.split(); chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 4 or (len(cur) >= 2 and w[-1] in ",.?!"):
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    # kekalkan *...* merentas cebisan
    fixed, open_ = [], False
    for c in chunks:
        s = " ".join(c)
        if open_: s = "*" + s
        open_ = s.count("*") % 2 == 1
        if open_: s += "*"
        fixed.append(s)
    tot = sum(len(c) for c in fixed); x = vt(a); span = vt(b) - vt(a)
    for c in fixed:
        d = span * len(c) / tot
        ass += f"Dialogue: 1,{ts(x)},{ts(x + d)},Sub,,0,0,0,,{kuning(c)}\n"; x += d
for i, a, b, txt in SUB:
    ass += f"Dialogue: 1,{ts(mula[i] + a)},{ts(mula[i] + b)},Sub,,0,0,0,,{txt}\n"
open("klip/subs.ass", "w", encoding="utf-8").write(ass)

with open(f"{SEG}/list.txt", "w") as f:
    for s in segs: f.write(f"file '{os.path.basename(s)}'\n")
run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{SEG}/list.txt", "-c", "copy", "klip/gabung.mp4"])

# overlay: kad langkah (masa sebut "Langkah n"), CTA komen, profil TikTok
L = [vt(17.46), vt(24.12), vt(32.14), vt(40.26)]
CTA_T, FOL_T = vt(54.96), vt(61.32)
SFX = [("sfx_whoosh", 0.0, -8), ("error", mula[1] + 0.8, -8), ("slip", mula[2] + 1.2, -6),
       ("sfx_whoosh", mula[3], -10), ("huh", mula[4] + 0.3, -4), ("slip", mula[5] + 0.3, -4),
       ("cricket", mula[6], -4), ("whoosh-cine", mula[7], -8), ("wow", vt(16.0), -14),
       *[("sfx_whoosh", x - 0.15, -8) for x in L], *[("sfx_ding", x + 0.25, -8) for x in L],
       ("yay", mula[21], -12), ("impact", CTA_T, -6), ("punch", FOL_T, -8)]

ins = ["-i", "klip/gabung.mp4", "-i", VO]
for n in range(1, 5): ins += ["-loop", "1", "-i", f"tools/ov/langkah-{n}.png"]
ins += ["-loop", "1", "-i", "tools/ov/cta-komen.png", "-loop", "1", "-i", "tools/tiktok-profil.png"]
base = len(ins) // 2  # bilangan input setakat ini (semua pasangan opsyen + fail)
ins_count = 2 + 4 + 2
fc, labels = [], []
for n, (a, b, off) in enumerate(VOFF):
    ms = int((a + off) * 1000)
    fc.append(f"[1:a]atrim={a}:{b},asetpts=PTS-STARTPTS,volume=1.5dB,adelay={ms}|{ms}[vo{n}]"); labels.append(f"[vo{n}]")
for n, (f, at, g) in enumerate(SFX):
    ins += ["-i", f"sfx/{f}.mp3"]
    ms = int(at * 1000)
    fc.append(f"[{ins_count + n}:a]volume={g}dB,adelay={ms}|{ms}[s{n}]"); labels.append(f"[s{n}]")
fc.append(f"[0:a]anull[a0]")
fc.append(f"[a0]{''.join(labels)}amix=inputs={len(labels)+1}:normalize=0,alimiter=limit=0.95[a]")
fc.append("[0:v]subtitles=klip/subs.ass[v0]")
prev = "v0"
for n in range(4):
    a = L[n]; b = a + 4.3
    fc.append(f"[{2+n}:v]format=rgba,scale=640:-1,fade=t=in:st={a}:d=0.2:alpha=1,fade=t=out:st={b-0.3}:d=0.3:alpha=1[k{n}]")
    fc.append(f"[{prev}][k{n}]overlay=x='if(lt(t,{a}+0.25),220+900*(1-(t-{a})/0.25),220)':y=170:enable='between(t,{a},{b})'[v{n+1}]")
    prev = f"v{n+1}"
fc.append(f"[6:v]format=rgba,scale=860:-1[c]")
fc.append(f"[{prev}][c]overlay=x=110:y='820+16*sin(2*PI*(t-{CTA_T})*2.5)':enable='gte(t,{CTA_T})'[v5]")
fc.append(f"[7:v]format=rgba,scale=760:-1[p]")
fc.append(f"[v5][p]overlay=x=160:y='if(lt(t,{FOL_T}+0.3),-600+(t-{FOL_T})/0.3*780,180)':enable='gte(t,{FOL_T})'[v]")
run(["ffmpeg", "-v", "error", "-y", *ins, "-filter_complex", ";".join(fc), "-map", "[v]", "-map", "[a]",
     "-t", f"{TOTAL:.3f}", "-c:v", "libx264", "-crf", "23", "-maxrate", "3300k", "-bufsize", "6600k", "-preset", "slow",
     "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", OUT])
run(["ffmpeg", "-v", "error", "-y", "-i", OUT, "-c:v", "libx264", "-crf", "26", "-preset", "medium",
     "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", OUT.replace(".mp4", "-kecil.mp4")])
print("siap", OUT, round(TOTAL, 2), "s", [round(m, 2) for m in mula], "L", [round(x, 2) for x in L])
