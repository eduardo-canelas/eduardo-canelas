"""Hold the brand lime's hue in the shadows (the same rule the site runs in its shader)."""
import sys, numpy as np
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
F=(0xc7-0x5f)/(0xef-0x5f); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def fix(a):
    a=a.astype(np.float32)/255; r,g,b=a[...,0].copy(),a[...,1],a[...,2]
    f=(r-b)/np.maximum(g-b,1e-4); s=(g-b)/np.maximum(g,1e-4)
    w=(b<=r)*(r<=g)*(f<=F)*ss(.15,.35,s)*ss(0,.2,f); a[...,0]=r+(b+F*(g-b)-r)*.8*w
    return (np.clip(a,0,1)*255+.5).astype(np.uint8)
def one(p):
    s,d=p; im=Image.open(s); x=np.array(im.convert('RGBA')); x[...,:3]=fix(x[...,:3]); Image.fromarray(x if im.mode=='RGBA' else x[...,:3]).save(d)
if __name__=='__main__':
    import pathlib; s,d=map(pathlib.Path,sys.argv[1:3]); d.mkdir(exist_ok=True,parents=True)
    with ProcessPoolExecutor(8) as e: list(e.map(one,[(p,d/p.name) for p in sorted(s.glob('*.png'))]))
