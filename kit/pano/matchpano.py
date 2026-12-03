"""Make a raw Blender 360 (hallway etc.) match the AI rooms' colours.
usage: python3 matchpano.py raw.jpg out.jpg render1.jpg:ai1.jpg [render2.jpg:ai2.jpg ...]"""
import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS=None
# learn render->photo colour mapping from all rooms (mean & std per channel in Lab-ish space), apply to a new render
def load(p,s=(1024,512)): return np.asarray(Image.open(p).convert('RGB').resize(s),np.float32)/255
pairs=[tuple(p.split(':')) for p in sys.argv[3:]]   # render.jpg:ai.jpg pairs from this house's finished rooms
R=np.concatenate([load(a).reshape(-1,3) for a,b in pairs]); A=np.concatenate([load(b).reshape(-1,3) for a,b in pairs])
# least-squares 3x3 + bias colour transform render -> photo (on the middle 70% rows to skip nadir/zenith)
X=np.c_[R,np.ones(len(R))]; Mx,_,_,_=np.linalg.lstsq(X,A,rcond=None)
src=load(sys.argv[1],None) if False else np.asarray(Image.open(sys.argv[1]).convert('RGB'),np.float32)/255
out=np.c_[src.reshape(-1,3),np.ones(src.shape[0]*src.shape[1])]@Mx
out=out.reshape(src.shape)
# pull floor-like saturated warm tones toward the photos' lighter oak
g=out.mean(-1,keepdims=True); out=g+(out-g)*0.8
Image.fromarray((np.clip(out,0,1)*255).astype(np.uint8)).resize((4096,2048),Image.LANCZOS).save(sys.argv[2],quality=88)
print(Mx.round(3))
