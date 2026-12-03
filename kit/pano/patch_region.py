"""Paste a fixed re-render region into a finished AI 360 (e.g. after cooktop.py changed the stove).
usage: python3 patch_region.py old_render.jpg new_render.jpg ai_pano.jpg out.jpg"""
import sys
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation, binary_opening, gaussian_filter
Image.MAX_IMAGE_PIXELS=None
old=np.asarray(Image.open(sys.argv[1]).convert('RGB'),np.float32)
new=np.asarray(Image.open(sys.argv[2]).convert('RGB'),np.float32)
d=np.abs(old-new).max(-1)
m=binary_opening(gaussian_filter(d,1.5)>18,iterations=2)
print('mask px',m.sum())
m=binary_dilation(m,iterations=6)
ai=Image.open(sys.argv[3]); W,H=ai.size
ai=np.asarray(ai,np.float32)
M=np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((W,H),Image.BILINEAR),np.float32)/255
M=gaussian_filter(M,10)
newU=np.asarray(Image.fromarray(new.astype(np.uint8)).resize((W,H),Image.LANCZOS),np.float32)
oldU=np.asarray(Image.fromarray(old.astype(np.uint8)).resize((W,H),Image.LANCZOS),np.float32)
ring=(M>0.02)&(M<0.3)
g=(ai[ring].mean(0)+1)/(oldU[ring].mean(0)+1); print('gain',g)
out=ai*(1-M[...,None])+np.clip(newU*g,0,255)*M[...,None]
Image.fromarray(out.astype(np.uint8)).save(sys.argv[4],quality=92)

