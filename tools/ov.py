"""Overlay PNG: kad LANGKAH 1-4 (kad Codex + pil label), pil CTA 'KOMEN AI'."""
from PIL import Image, ImageDraw, ImageFont
import os
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = "C:/Windows/Fonts/Montserrat-Black.ttf"
OR, KU, PU = (255, 122, 0, 255), (255, 214, 0, 255), (255, 255, 255, 255)
LAB = [("LANGKAH 1", "CLAUDE: SKRIP + CAPTION"), ("LANGKAH 2", "CHATGPT: KEMAS GAMBAR"),
       ("LANGKAH 3", "LIVELAH: GAMBAR JADI VIDEO"), ("LANGKAH 4", "POST 5 PLATFORM")]

def rounded(im, r):
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, *im.size), r, fill=255)
    im.putalpha(m); return im

for n, (a, b) in enumerate(LAB, 1):
    W = 820
    card = Image.open(f"tools/langkah-{n}.png").convert("RGBA")
    card = rounded(card.resize((W, int(card.height * W / card.width))), 44)
    H = card.height + 190
    im = Image.new("RGBA", (W + 20, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((10, 0, W + 10, 160), 40, fill=(20, 12, 30, 235), outline=OR, width=5)
    f1, f2 = ImageFont.truetype(F, 64), ImageFont.truetype(F, 40)
    for t, f, y, c in [(a, f1, 14, OR), (b, f2, 96, PU)]:
        w = d.textlength(t, font=f); d.text(((W + 20 - w) / 2, y), t, font=f, fill=c)
    im.alpha_composite(card, (10, 180))
    d.rounded_rectangle((10, 180, W + 10, 180 + card.height), 44, outline=(255, 255, 255, 200), width=4)
    if n == 1:
        lg = Image.open("tools/claude.png").convert("RGBA"); lg.thumbnail((130, 130))
        im.alpha_composite(lg, (W - 150, 200))
    im.save(f"tools/ov/langkah-{n}.png")

# CTA komen
W, H = 900, 300
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
d.rounded_rectangle((0, 0, W, 230), 70, fill=(255, 122, 0, 245), outline=PU, width=6)
for t, f, y, c in [("KOMEN \"AI\"", ImageFont.truetype(F, 84), 22, PU),
                   ("Pakya bagi senarai tool + prompt penuh", ImageFont.truetype(F, 34), 140, (30, 10, 0, 255))]:
    w = d.textlength(t, font=f); d.text(((W - w) / 2, y), t, font=f, fill=c)
d.polygon([(W // 2 - 50, 230), (W // 2 + 50, 230), (W // 2, 298)], fill=(255, 122, 0, 255))
im.save("tools/ov/cta-komen.png")
print("ok")
