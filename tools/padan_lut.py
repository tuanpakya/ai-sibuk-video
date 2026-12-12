"""Jana LUT .cube yang memadankan warna/lighting klip AI dengan rakaman asli user.
Lab: padanan histogram L (quantile, kekuatan S_L) + pindahan min/std a,b (Reinhard, kekuatan S_AB).
Guna: python tools/padan_lut.py <asli.mp4|gambar> <klip.mp4> <out.cube> [S_L] [S_AB]
"""
import subprocess, sys
import numpy as np

W, H = 135, 240

def frames(path, n=40):
    if path.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
        from PIL import Image
        im = Image.open(path).convert("RGB")
        a = np.asarray(im).astype(np.float64)
        rows = np.where(a.mean(2).mean(1) > 8)[0]          # buang bar hitam atas/bawah
        a = a[rows[0] + 4: rows[-1] - 4]
        return a.reshape(-1, 3) / 255.0
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                               capture_output=True, text=True).stdout)
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-vf", f"fps={n/dur},scale={W}:{H}",
                          "-f", "rawvideo", "-pix_fmt", "rgb24", "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.uint8).reshape(-1, 3).astype(np.float64) / 255.0

def srgb2lin(c): return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
def lin2srgb(c): return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 0, None) ** (1 / 2.4) - 0.055)
M = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
WP = np.array([0.95047, 1.0, 1.08883])

def rgb2lab(rgb):
    xyz = srgb2lin(rgb) @ M.T / WP
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[:, 1] - 16, 500 * (f[:, 0] - f[:, 1]), 200 * (f[:, 1] - f[:, 2])], 1)

def lab2rgb(lab):
    fy = (lab[:, 0] + 16) / 116; fx = fy + lab[:, 1] / 500; fz = fy - lab[:, 2] / 200
    f = np.stack([fx, fy, fz], 1)
    xyz = np.where(f ** 3 > 0.008856, f ** 3, (f - 16 / 116) / 7.787) * WP
    return np.clip(lin2srgb(xyz @ np.linalg.inv(M).T), 0, 1)

def main():
    ref, src, out = sys.argv[1:4]
    s_l = float(sys.argv[4]) if len(sys.argv) > 4 else 0.8
    s_ab = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
    R, S = rgb2lab(frames(ref)), rgb2lab(frames(src))
    q = np.linspace(0, 100, 101)
    qs, qr = np.percentile(S[:, 0], q), np.percentile(R[:, 0], q)
    qs = np.maximum.accumulate(qs + np.arange(101) * 1e-6)  # mesti menaik
    mu_s, sd_s = S[:, 1:].mean(0), S[:, 1:].std(0) + 1e-6
    mu_r, sd_r = R[:, 1:].mean(0), R[:, 1:].std(0)

    N = 33
    g = np.linspace(0, 1, N)
    b, gg, r = np.meshgrid(g, g, g, indexing="ij")  # .cube: R paling laju
    grid = np.stack([r.ravel(), gg.ravel(), b.ravel()], 1)
    lab = rgb2lab(grid)
    L2 = np.interp(lab[:, 0], qs, qr)
    lab[:, 0] = lab[:, 0] + s_l * (L2 - lab[:, 0])
    ab2 = (lab[:, 1:] - mu_s) / sd_s * sd_r + mu_r
    lab[:, 1:] = lab[:, 1:] + s_ab * (ab2 - lab[:, 1:])
    rgb = lab2rgb(lab)
    with open(out, "w") as f:
        f.write(f"TITLE \"padan asli\"\nLUT_3D_SIZE {N}\n")
        for p in rgb: f.write(f"{p[0]:.6f} {p[1]:.6f} {p[2]:.6f}\n")
    print(out, "L src p10/50/90", np.round(qs[[10, 50, 90]], 1), "ref", np.round(qr[[10, 50, 90]], 1),
          "ab src", np.round(mu_s, 1), np.round(sd_s, 1), "ref", np.round(mu_r, 1), np.round(sd_r, 1))

if __name__ == "__main__":
    main()
