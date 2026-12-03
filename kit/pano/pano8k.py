import numpy as np, sys
from PIL import Image
from cube import F, sample
def faces_dir(d):
    return {n: np.asarray(Image.open(f'{d}/{n}.png').convert('RGB')).astype(np.float32) for n in F}
def build(faces, W, out, band=256):
    H = W // 2; res = np.zeros((H, W, 3), np.uint8)
    u = ((np.arange(W) + 0.5) / W).astype(np.float32)
    for y0 in range(0, H, band):
        v = ((np.arange(y0, min(H, y0 + band)) + 0.5) / H).astype(np.float32)
        U, V = np.meshgrid(u, v)
        lon = (U - 0.5) * 2 * np.pi; lat = (0.5 - V) * np.pi
        d = np.stack([np.cos(lat) * np.sin(lon), np.sin(lat), -np.cos(lat) * np.cos(lon)], -1).astype(np.float32)
        out_b = np.zeros(d.shape, np.float32)
        dots = {n: d @ np.array(f, np.float32) for n, (f, r, up) in F.items()}
        best = np.argmax(np.stack([dots[n] for n in F], -1), -1)
        for i, (n, (f, r, up)) in enumerate(F.items()):
            m = best == i
            if not m.any(): continue
            df = dots[n][m]; dd = d[m]
            a = (dd @ np.array(r, np.float32)) / df; b = (dd @ np.array(up, np.float32)) / df
            N = faces[n].shape[0]
            out_b[m] = sample(faces[n], (a + 1) / 2, (1 - b) / 2)
        # soften cube seams
        s = np.sort(np.abs(d), -1); w = np.clip(1 - ((s[..., 2] - s[..., 1]) / s[..., 2]) / 0.01, 0, 1)
        res[y0:y0 + len(v)] = out_b.clip(0, 255).astype(np.uint8)
    Image.fromarray(res).save(out, quality=88)
if __name__ == '__main__':
    build(faces_dir(sys.argv[1]), int(sys.argv[2]), sys.argv[3])
