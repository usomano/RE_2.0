"""Re-print a Minor Index dot field as a loop: the field is read back from the
plate's own SVG (one dot per screen cell, radius = coverage), stripped of every
word, cut square, then wobbled (sWobble) and screened again frame by frame.

Used for the Matematica Automatizzata and Ripple Skinning cards (Talks): the
fields come from minor-index-atelier's trailer and invite SVGs. Render the PNG
frames with render(), then encode a square H.264 loop with ffmpeg and save
frame 0 beside it as .webp (the poster build.py looks for).
"""
import sys, math, numpy as np
from PIL import Image, ImageDraw

def grid_field(dots, pitch, x0, y0, cols, rows):
    F = np.zeros((rows, cols), np.float32)
    for x, y, r in dots:
        i = int(round((y - y0) / pitch)); j = int(round((x - x0) / pitch))
        if 0 <= i < rows and 0 <= j < cols:
            F[i, j] = max(F[i, j], min(1.0, r / (pitch / 2)))
    return F

def sample(Fimg, W, H, xs, ys):
    # bilinear lookup of the field (as float image) at fractional positions in [0,1]
    F = Fimg
    h, w = F.shape
    u = np.clip(xs * (w - 1), 0, w - 1.001); v = np.clip(ys * (h - 1), 0, h - 1.001)
    j = u.astype(int); i = v.astype(int); a = u - j; b = v - i
    return (F[i, j] * (1 - a) * (1 - b) + F[i, j + 1] * a * (1 - b) +
            F[i + 1, j] * (1 - a) * b + F[i + 1, j + 1] * a * b)

def star(d, cx, cy, r, n=8):
    pts = []
    for k in range(2 * n):
        rr = r if k % 2 == 0 else r * 0.5
        t = math.pi * k / n
        pts.append((cx + rr * math.cos(t), cy + rr * math.sin(t)))
    d.polygon(pts, fill=d.ink)

def render(F, size, cols, ink, bg, frames, amp, waves, shapes, out, floor=0.0, ss=2):
    S = size * ss; pitch = S / cols
    n = cols
    cy, cx = np.mgrid[0:n, 0:n]
    px = (cx + 0.5) / n; py = (cy + 0.5) / n
    rng = np.random.default_rng(7)
    for f in range(frames):
        t = 2 * math.pi * f / frames
        dx = np.zeros_like(px); dy = np.zeros_like(py)
        for (kx, ky, sp, ph) in waves:
            dx += np.sin(kx * px * 2 * math.pi + ky * py * 2 * math.pi + sp * t + ph)
            dy += np.cos(ky * px * 2 * math.pi - kx * py * 2 * math.pi + sp * t + ph * 1.7)
        dx *= amp / len(waves); dy *= amp / len(waves)
        c = sample(F, 0, 0, px + dx, py + dy)
        c = np.maximum(c, floor)
        im = Image.new('RGB', (S, S), bg); d = ImageDraw.Draw(im); d.ink = ink
        bucket = f // 3
        for i in range(n):
            for j in range(n):
                r = float(c[i, j]) * pitch / 2
                if r < 0.35 * ss: continue
                x = (j + 0.5) * pitch; y = (i + 0.5) * pitch
                k = 0
                if shapes:
                    h = (i * 73856093 ^ j * 19349663 ^ bucket * 83492791) % 100
                    k = 0 if h < 70 else (1 if h < 90 else 2)
                if k == 0: d.ellipse((x - r, y - r, x + r, y + r), fill=ink)
                elif k == 1: d.rectangle((x - r * 0.9, y - r * 0.9, x + r * 0.9, y + r * 0.9), fill=ink)
                else: star(d, x, y, r * 1.15)
        im.resize((size, size), Image.LANCZOS).save(f'{out}-{f:03d}.png')
