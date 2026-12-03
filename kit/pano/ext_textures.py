"""Cut seamless tiling textures out of the photo-real views (free, local). usage: python make_tex.py <shots dir> <out dir>"""
import sys, os, json, numpy as np
from PIL import Image
D, OUT = sys.argv[1], sys.argv[2]
CUTS = {   # name: (view, x0, y0, x1, y1 as fractions, out w, out h)
  't_ivy':      ('B_d', 0.05, 0.00, 0.55, 0.50, 1024, 1024),
  't_sage':     ('C_r', 0.20, 0.10, 0.95, 0.85, 1024, 1024),
  't_concrete': ('C_d', 0.22, 0.05, 0.86, 0.69, 1024, 1024),
  't_shrub':    ('C_l', 0.37, 0.44, 0.62, 0.60, 768, 512),
  't_bloom':    ('B_f', 0.45, 0.30, 0.75, 0.60, 768, 768),
  't_hill':     ('C_l', 0.05, 0.62, 0.55, 0.78, 1024, 512),
  't_planks':   ('C_l', 0.08, 0.80, 0.60, 0.95, 1024, 384),
}
def seamless(a):
    h, w, _ = a.shape; s = np.roll(np.roll(a, h // 2, 0), w // 2, 1)
    y = np.minimum(np.arange(h), h - 1 - np.arange(h)) / (h / 2); x = np.minimum(np.arange(w), w - 1 - np.arange(w)) / (w / 2)
    m = np.clip(np.minimum.outer(y, x) * 2.2, 0, 1)[..., None]   # 1 in the middle, 0 at the edges
    return a * m + s * (1 - m)
for name, (v, x0, y0, x1, y1, W, H) in CUTS.items():
    im = Image.open(os.path.join(D, 'p_' + v + '_sharp.png')).convert('RGB'); w, h = im.size
    c = im.crop((int(x0 * w), int(y0 * h), int(x1 * w), int(y1 * h))).resize((W, H), Image.LANCZOS)
    a = seamless(np.asarray(c, np.float32))
    Image.fromarray(a.clip(0, 255).astype(np.uint8)).save(os.path.join(OUT, name + '.jpg'), quality=86)
# cream stucco for the garage: the sage stucco recoloured to the garage's cream
a = np.asarray(Image.open(os.path.join(OUT, 't_sage.jpg')), np.float32); m = a.reshape(-1, 3).mean(0)
cream = (a - m) * 1.1 + np.array([232, 222, 192], np.float32)
Image.fromarray(cream.clip(0, 255).astype(np.uint8)).save(os.path.join(OUT, 't_cream.jpg'), quality=86)
print(sorted(f for f in os.listdir(OUT) if f.startswith('t_')))
