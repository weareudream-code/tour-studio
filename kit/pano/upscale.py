"""Free AI sharpening (Real-ESRGAN, CPU). usage: python3 upscale.py in.png out.png [--model general|plus] [--scale 2|4]
Weights: realesr-general-x4v3.pth (fast) or RealESRGAN_x4plus.pth (best) from github.com/xinntao/Real-ESRGAN/releases"""
import sys, os, argparse, numpy as np, torch
from PIL import Image
from spandrel import ModelLoader
ap = argparse.ArgumentParser(); ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--model', default='general'); ap.add_argument('--scale', type=float, default=2); ap.add_argument('--tile', type=int, default=512)
ap.add_argument('--weights', default=os.environ.get('ESRGAN_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models')))
a = ap.parse_args()
torch.set_num_threads(os.cpu_count() or 2)
dev = 'mps' if torch.backends.mps.is_available() else 'cuda' if torch.cuda.is_available() else 'cpu'
w = {'general': 'realesr-general-x4v3.pth', 'plus': 'RealESRGAN_x4plus.pth'}[a.model]
m = ModelLoader().load_from_file(os.path.join(a.weights, w)).eval().to(dev)
img = np.asarray(Image.open(a.inp).convert('RGB'), np.float32) / 255
H, W, _ = img.shape; S = m.scale; T = a.tile; P = 16
out = np.zeros((H * S, W * S, 3), np.float32)
with torch.inference_mode():
    for y in range(0, H, T):
        for x in range(0, W, T):
            y0, x0, y1, x1 = max(0, y - P), max(0, x - P), min(H, y + T + P), min(W, x + T + P)
            t = torch.from_numpy(np.ascontiguousarray(img[y0:y1, x0:x1])).permute(2, 0, 1)[None].to(dev)
            r = m(t)[0].permute(1, 2, 0).clamp(0, 1).float().cpu().numpy()
            oy, ox = (y - y0) * S, (x - x0) * S; h, w_ = min(T, H - y) * S, min(T, W - x) * S
            out[y * S:y * S + h, x * S:x * S + w_] = r[oy:oy + h, ox:ox + w_]
res = Image.fromarray((out * 255 + 0.5).astype(np.uint8))
if a.scale != S: res = res.resize((int(W * a.scale), int(H * a.scale)), Image.LANCZOS)
res.save(a.out, quality=93); print('saved', a.out, res.size)
