"""Jana LUT 3D "filem hangat" (33^3) -> tools/filem-hangat.cube

Ton gaya filem Kodak untuk buang rupa AI yang licin:
- S-curve lembut, hitam diangkat (pudar), highlight dilembutkan
- highlight hangat (oren), bayang sedikit teal-hijau
- hijau dikurangkan sedikit, saturasi keseluruhan -8%
"""
import os, sys
import numpy as np

N = 33
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "filem-hangat.cube")


def s_curve(x, k=0.55):
    # campuran linear + smoothstep -> kontras lembut
    s = x * x * (3 - 2 * x)
    return x + (s - x) * k


def grade(r, g, b):
    rgb = np.stack([r, g, b], -1)
    # kontras
    rgb = s_curve(rgb)
    luma = (rgb @ np.array([0.2126, 0.7152, 0.0722]))[..., None]
    # saturasi -8%
    rgb = luma + (rgb - luma) * 0.92
    # hijau tulen dikurangkan (hijau lebih tinggi dari merah & biru)
    gdom = np.clip(rgb[..., 1] - np.maximum(rgb[..., 0], rgb[..., 2]), 0, 1)
    rgb[..., 1] -= gdom * 0.25
    # split tone: bayang teal, highlight oren
    w_sh = np.clip(1 - luma * 2.2, 0, 1)
    w_hi = np.clip((luma - 0.45) * 1.8, 0, 1)
    rgb += w_sh * np.array([-0.025, 0.008, 0.02])
    rgb += w_hi * np.array([0.045, 0.012, -0.04])
    # hangat keseluruhan sedikit
    rgb *= np.array([1.015, 1.0, 0.97])
    # hitam diangkat, putih dilembutkan
    rgb = 0.035 + rgb * (0.96 - 0.035)
    return np.clip(rgb, 0, 1)


def main():
    t = np.linspace(0, 1, N)
    # susunan .cube: R paling laju, kemudian G, kemudian B
    b, g, r = np.meshgrid(t, t, t, indexing="ij")
    out = grade(r, g, b).reshape(-1, 3)
    with open(OUT, "w", newline="\n") as f:
        f.write('TITLE "Filem Hangat"\nLUT_3D_SIZE %d\n' % N)
        for v in out:
            f.write("%.6f %.6f %.6f\n" % tuple(v))
    print("OK", OUT)


if __name__ == "__main__":
    main()
