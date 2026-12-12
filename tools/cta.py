"""Pil CTA ungu 'KLIK BUTTON / LINK DI KOMEN' + anak panah (PNG lutsinar) untuk overlay akhir."""
from PIL import Image, ImageDraw, ImageFont
W, H = 900, 380
im = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
F = "C:/Windows/Fonts/Montserrat-Black.ttf"
f1, f2 = ImageFont.truetype(F, 58), ImageFont.truetype(F, 36)
d.rounded_rectangle((0, 20, W, 250), 70, fill=(124, 77, 255, 245), outline=(255, 255, 255, 255), width=6)
for txt, f, y, col in [("KLIK BUTTON", f1, 50, (255, 255, 255, 255)),
                       ("ATAU LINK DI KOMEN", f1, 120, (255, 214, 0, 255)),
                       ("Mula RM39 sebulan • Bayar FPX", f2, 195, (255, 255, 255, 230))]:
    w = d.textlength(txt, font=f); d.text(((W - w) / 2, y), txt, font=f, fill=col)
cx = W // 2
d.polygon([(cx - 55, 270), (cx + 55, 270), (cx, 370)], fill=(255, 214, 0, 255), outline=(30, 30, 30, 255))
im.save("tools/cta.png")
