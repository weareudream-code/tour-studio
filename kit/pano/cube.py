import numpy as np, sys
from PIL import Image
# faces: name -> (forward, right, up) direction vectors in world (x east?, we use generic xyz)
F = {'front':((0,0,-1),(1,0,0),(0,1,0)), 'right':((1,0,0),(0,0,1),(0,1,0)), 'back':((0,0,1),(-1,0,0),(0,1,0)),
     'left':((-1,0,0),(0,0,-1),(0,1,0)), 'up':((0,1,0),(1,0,0),(0,0,1)), 'down':((0,-1,0),(1,0,0),(0,0,-1))}
def dir2uv(d):
    x,y,z=d[...,0],d[...,1],d[...,2]
    lon=np.arctan2(x,-z)            # 0 at front(-z), + to the right
    lat=np.arcsin(np.clip(y/np.linalg.norm(d,axis=-1),-1,1))
    return lon/(2*np.pi)+0.5, 0.5-lat/np.pi
def sample(img,u,v):
    H,W=img.shape[:2]; x=(u%1)*W-0.5; y=np.clip(v*H-0.5,0,H-1)
    x0=np.floor(x).astype(int); y0=np.floor(y).astype(int); fx=x-x0; fy=y-y0
    x1=(x0+1)%W; x0%=W; y1=np.clip(y0+1,0,H-1)
    a=img[y0,x0]*(1-fx)[...,None]+img[y0,x1]*fx[...,None]; b=img[y1,x0]*(1-fx)[...,None]+img[y1,x1]*fx[...,None]
    return a*(1-fy)[...,None]+b*fy[...,None]
def to_cube(pano,N):
    img=np.asarray(Image.open(pano).convert('RGB')).astype(np.float32)
    t=(np.arange(N)+0.5)/N*2-1; a,b=np.meshgrid(t,-t)
    for n,(f,r,u) in F.items():
        d=np.array(f)[None,None]+a[...,None]*np.array(r)+b[...,None]*np.array(u)
        uu,vv=dir2uv(d); Image.fromarray(sample(img,uu,vv).clip(0,255).astype(np.uint8)).save(f'{n}.png')
def to_pano(prefix,W,out):
    H=W//2; u=(np.arange(W)+0.5)/W; v=(np.arange(H)+0.5)/H; U,V=np.meshgrid(u,v)
    lon=(U-0.5)*2*np.pi; lat=(0.5-V)*np.pi
    d=np.stack([np.cos(lat)*np.sin(lon), np.sin(lat), -np.cos(lat)*np.cos(lon)],-1)
    out_img=np.zeros((H,W,3),np.float32)
    faces={n:np.asarray(Image.open(f'{prefix}{n}.png').convert('RGB')).astype(np.float32) for n in F}
    for n,(f,r,up) in F.items():
        f,r,up=map(np.array,(f,r,up)); df=d@f
        m=(df>0)
        for n2,(f2,_,_) in F.items():
            if n2!=n: m&= df>=d@np.array(f2)
        a=(d@r)/np.where(df>0,df,1); b=(d@up)/np.where(df>0,df,1)
        N=faces[n].shape[0]; px=((a+1)/2)*N; py=((1-b)/2)*N
        uu=px/N; vv=py/N
        s=sample(faces[n],uu,vv)  # wraps x but faces don't wrap; fine inside mask
        out_img[m]=s[m]
    Image.fromarray(out_img.clip(0,255).astype(np.uint8)).save(out,quality=92)
if __name__=='__main__':
    if sys.argv[1]=='split': to_cube(sys.argv[2],int(sys.argv[3]))
    else: to_pano(sys.argv[2],int(sys.argv[3]),sys.argv[4])
