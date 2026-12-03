import numpy as np
from PIL import Image, ImageFilter
from cube import F, sample
from scipy.ndimage import gaussian_filter, gaussian_filter1d
NAMES=list(F)
def proj(d):
    """direction(s) -> face index, u, v"""
    dots=np.stack([d@np.array(F[n][0],np.float32) for n in NAMES],-1)
    fi=np.argmax(dots,-1); out_u=np.zeros(d.shape[:-1],np.float32); out_v=np.zeros_like(out_u)
    for i,n in enumerate(NAMES):
        m=fi==i
        if not m.any(): continue
        f,r,up=[np.array(x,np.float32) for x in F[n]]
        df=d[m]@f; out_u[m]=((d[m]@r)/df+1)/2; out_v[m]=(1-(d[m]@up)/df)/2
    return fi,out_u,out_v
def fix(faces, R=None, sigma=40, iters=2):
    N=next(iter(faces.values())).shape[0]; R=R or N//2
    for _ in range(iters):
        blur={n:gaussian_filter(faces[n],(12,12,0)) for n in NAMES}
        corr={n:np.zeros((N,N,3),np.float32) for n in NAMES}
        t=(np.arange(N)+0.5)/N*2-1
        for n in NAMES:
            f,r,up=[np.array(x,np.float32) for x in F[n]]
            for edge in ('top','bottom','left','right'):
                eps=1.0+2.0/N
                if edge=='top': a=t; b=np.full(N,eps); ins=(a, np.full(N,1-2.0/N))
                if edge=='bottom': a=t; b=np.full(N,-eps); ins=(a, np.full(N,-1+2.0/N))
                if edge=='left': a=np.full(N,-eps); b=-t; ins=(np.full(N,-1+2.0/N), b)
                if edge=='right': a=np.full(N,eps); b=-t; ins=(np.full(N,1-2.0/N), b)
                d=(f[None]+a[:,None]*r[None]+b[:,None]*up[None]).astype(np.float32)
                fi,u,v=proj(d)
                other=np.zeros((N,3),np.float32)
                for i,m in enumerate(NAMES):
                    mm=fi==i
                    if mm.any(): other[mm]=sample(blur[m],u[mm][None],v[mm][None])[0]
                mine=sample(blur[n],((ins[0]+1)/2)[None],((1-ins[1])/2)[None])[0]
                diff=gaussian_filter1d((other-mine)/2,sigma,axis=0,mode='nearest')
                w=np.clip(1-np.arange(N)/R,0,1)**2
                if edge=='top': corr[n]+=w[:,None,None]*diff[None,:,:]
                if edge=='bottom': corr[n]+=w[::-1][:,None,None]*diff[None,:,:]
                if edge=='left': corr[n]+=w[None,:,None]*diff[:,None,:]
                if edge=='right': corr[n]+=w[::-1][None,:,None]*diff[:,None,:]
        for n in NAMES: faces[n]=np.clip(faces[n]+corr[n],0,255)
    return faces

def feather(faces, B=48):
    """cross-fade real pixels across each cube edge so content mismatches melt into a soft transition"""
    N=next(iter(faces.values())).shape[0]
    src={n:faces[n].copy() for n in NAMES}
    out={n:faces[n].copy() for n in NAMES}
    f_=lambda n:[np.array(x,np.float32) for x in F[n]]
    for n in NAMES:
        f,r,up=f_(n)
        t=(np.arange(N)+0.5)/N*2-1
        k=np.arange(B)
        # coordinate of the k-th pixel in from the edge, and its mirror just across the edge
        for edge in ('top','bottom','left','right'):
            inner=1-(2*k+1)/N; outer=1+(2*k+1)/N
            if edge in ('top','bottom'):
                s=1 if edge=='top' else -1
                A=np.broadcast_to(t[None,:],(B,N)); Bm=np.broadcast_to((s*outer)[:,None],(B,N))
            else:
                s=-1 if edge=='left' else 1
                A=np.broadcast_to((s*outer)[:,None],(B,N)); Bm=np.broadcast_to(-t[None,:],(B,N))
            d=(f[None,None]+A[...,None]*r+Bm[...,None]*up).astype(np.float32)
            fi,u,v=proj(d.reshape(-1,3))
            other=np.zeros((B*N,3),np.float32)
            for i,m in enumerate(NAMES):
                mm=fi==i
                if mm.any(): other[mm]=sample(src[m],u[mm][None],v[mm][None])[0]
            other=other.reshape(B,N,3)
            w=(0.5*(1-(k+0.5)/B)**1.5)[:,None,None]
            if edge=='top':    out[n][:B]   = out[n][:B]*(1-w)+other*w
            if edge=='bottom': out[n][-B:]  = out[n][-B:]*(1-w[::-1])+other[::-1]*w[::-1]
            if edge=='left':   out[n][:,:B] = out[n][:,:B]*(1-w.transpose(1,0,2))+other.transpose(1,0,2)*w.transpose(1,0,2)
            if edge=='right':  out[n][:,-B:]= out[n][:,-B:]*(1-w.transpose(1,0,2)[:,::-1])+other.transpose(1,0,2)[:,::-1]*w.transpose(1,0,2)[:,::-1]
    return out
