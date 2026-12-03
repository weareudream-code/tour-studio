"""Turn AI-edited cube faces into a seamless 8K 360.
usage: python3 finalize.py <ai_faces_dir> <render_faces_dir> <out.jpg> [replace_faces_csv] [greenfix_faces_csv]
 ai_faces_dir: front/right/back/left/down.png (AI-edited + sharpened); render_faces_dir: front..down + up.png from cube.py
 replace_faces: faces to swap back to the render (e.g. 'down' when the AI mangled the floor/nadir)
 greenfix_faces: faces where the AI invented green plants/cabinets to remove (avoid if it leaves ghosts)"""
import sys, numpy as np
from PIL import Image, ImageFilter
import os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import cube
src, orig_dir, out = sys.argv[1], sys.argv[2], sys.argv[3]
N=2048; side=['front','right','back','left']
L=lambda p: np.asarray(Image.open(p).convert('RGB').resize((N,N),Image.LANCZOS)).astype(np.float32)
f={n:L(f'{src}/{n}.png') for n in side+['down']}
orig={n:L(f'{orig_dir}/{n}.png') for n in side+['up']}
g=np.mean([f[n][:80].reshape(-1,3).mean(0) for n in side],0)/np.mean([orig[n][:80].reshape(-1,3).mean(0) for n in side],0)
f['up']=np.clip(orig['up']*g,0,255)
m=np.mean([f[n].reshape(-1,3).mean(0) for n in side],0)
for n in side: f[n]=np.clip(f[n]*(0.5+0.5*m/f[n].reshape(-1,3).mean(0)),0,255)
import os; os.makedirs(src+'/fx',exist_ok=True)
# optional: replace whole faces with the original render (colour matched)
for n in (sys.argv[4].split(',') if len(sys.argv)>4 and sys.argv[4] else []):
    o=orig[n] if n in orig else L(f'{orig_dir}/{n}.png')
    f[n]=np.clip(o*g,0,255)
# optional: put original render back where AI invented green objects
if len(sys.argv)>5 and sys.argv[5]:
    for n in sys.argv[5].split(','):
        o=(orig[n] if n in orig else L(f'{orig_dir}/{n}.png'))*g; a=f[n]
        def green(x): return (x[...,1]-np.maximum(x[...,0],x[...,2]))
        m=(green(a)>10)&(green(o)<6)
        from scipy.ndimage import binary_opening, binary_dilation, gaussian_filter
        m=binary_dilation(binary_opening(m,iterations=3),iterations=25)
        w=gaussian_filter(m.astype(np.float32),12)[...,None]
        f[n]=np.clip(a*(1-w)+o*w,0,255); print('greenfix',n,int(m.sum()))
import seamfix; f=seamfix.fix(f,sigma=20,iters=3); f=seamfix.feather(f)
for n,a in f.items(): Image.fromarray(a.astype(np.uint8)).save(f'{src}/fx/{n}.png')
import pano8k; pano8k.build(pano8k.faces_dir(src+'/fx'), 8192, out)
print('ok', out)
