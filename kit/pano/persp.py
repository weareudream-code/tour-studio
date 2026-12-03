import numpy as np, sys
from PIL import Image
def view(pano, yaw, pitch, fov=75, W=900, H=560):
    img=np.asarray(Image.open(pano).convert('RGB')).astype(np.float32); Hp,Wp=img.shape[:2]
    f=0.5*W/np.tan(np.radians(fov)/2); x,y=np.meshgrid(np.arange(W)-W/2, np.arange(H)-H/2)
    d=np.stack([x, -y, -np.full_like(x,f)],-1); d/=np.linalg.norm(d,axis=-1,keepdims=True)
    cp,sp=np.cos(pitch),np.sin(pitch); d=d@np.array([[1,0,0],[0,cp,sp],[0,-sp,cp]])
    cy,sy=np.cos(yaw),np.sin(yaw); d=d@np.array([[cy,0,-sy],[0,1,0],[sy,0,cy]])
    lon=np.arctan2(d[...,0],-d[...,2]); lat=np.arcsin(d[...,1])
    u=((lon/(2*np.pi)+0.5)*Wp).astype(int)%Wp; v=np.clip(((0.5-lat/np.pi)*Hp).astype(int),0,Hp-1)
    return Image.fromarray(img[v,u].astype(np.uint8))
if __name__=='__main__':
    ims=[view(sys.argv[1],float(a),float(b)) for a,b in zip(sys.argv[3::2],sys.argv[4::2])]
    W=Image.new('RGB',(900*len(ims),560)); [W.paste(im,(i*900,0)) for i,im in enumerate(ims)]; W.save(sys.argv[2])
