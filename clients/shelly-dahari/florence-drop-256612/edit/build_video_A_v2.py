# Showcase v4: hard cuts, colour-matched clips, mild sharpening, unified grain, light sweep on the closing shot.
import glob, sys, numpy as np
from PIL import Image, ImageFilter
SRC='/home/user/jewelry/clients/shelly-dahari/florence-drop-256612/source/'
W,H=1080,1526; FPS=30
rng=np.random.default_rng(7)
def src(p): return Image.open(glob.glob(SRC+p+'_*.png')[0]).convert('RGB')
def still(p,foc,z0,z1,dur,sweep=None):
    im=src(p).resize((W*2,H*2),Image.LANCZOS).filter(ImageFilter.UnsharpMask(radius=3,percent=45,threshold=2)); n=int(dur*FPS)
    def get(j):
        z=z0+(z1-z0)*j/(n-1); sw,sh=2*W/z,2*H/z; fx,fy=foc[0]/580*2*W,foc[1]/820*2*H
        k=min((z-1)/0.18*0.9,1) if z>1 else 0
        cx=min(max(W+(fx-W)*k,sw/2),2*W-sw/2); cy=min(max(H+(fy-H)*k,sh/2),2*H-sh/2)
        f=np.asarray(im.transform((W,H),Image.AFFINE,(sw/W,0,cx-sw/2,0,sh/H,cy-sh/2),Image.BICUBIC),dtype=np.float32)
        if sweep:
            (sx,sy),t0,t1=sweep; t=j/FPS
            if t0<=t<=t1:
                px=(sx/580*2*W-(cx-sw/2))/(sw/W); py=(sy/820*2*H-(cy-sh/2))/(sh/H)   # pendant in output pixels
                yy,xx=np.mgrid[0:H,0:W].astype(np.float32); R=120.0
                u=(t-t0)/(t1-t0); off=(-1.3+2.6*u)*R
                d=((xx-px)*0.82+(yy-py)*0.57)-off
                I=np.exp(-(d/20.0)**2)*np.exp(-((xx-px)**2+(yy-py)**2)/(2*(R*0.8)**2))*0.55*np.sin(np.pi*u)**0.5
                f=255-(255-f)*(1-I[...,None])          # screen blend
        return f
    return n,get
def clip(d,ref,box,t0,dur):
    """Higgsfield draft clip: colour-matched to her original photo (ref, cropped to box), mildly sharpened."""
    fs=sorted(glob.glob(f'v4/{d}/*.jpg'))[int(t0*FPS):int((t0+dur)*FPS)]
    first=np.asarray(Image.open(sorted(glob.glob(f'v4/{d}/*.jpg'))[0]).convert('RGB').resize((270,381)),dtype=np.float32)
    r=np.asarray(src(ref).crop(box).resize((270,381)),dtype=np.float32)
    gain=r.std((0,1))/first.std((0,1)); gain=np.clip(gain,0.9,1.1); offs=r.mean((0,1))-first.mean((0,1))*gain
    def get(j):
        im=Image.open(fs[j]).convert('RGB').filter(ImageFilter.UnsharpMask(radius=2.2,percent=55,threshold=2))
        return np.asarray(im,dtype=np.float32)*gain+offs
    return len(fs),get
B=(14*580/560,0,580-14*580/560,820)   # same horizontal crop as applied to the clips
segs=[still('07',(286,440),1.00,1.10,1.3), still('02',(250,640),1.12,1.03,1.2),
      clip('long','06',B,0.2,2.6),
      clip('hand','03',B,0.45,1.15),      # hand rises and the fingertip reaches the pendant; cut on the touch
      clip('hq','03',B,0.6,3.4)]         # closer part of the calm close-up
segs.append(still('01',(294,668),1.00,1.10,2.3,sweep=((294,668),0.7,1.5)))
g=0
for n,get in segs:
    for j in range(n):
        f=get(j)+rng.normal(0,3.2,(H,W,1)).astype(np.float32)      # same fine grain on every shot
        Image.fromarray(f.clip(0,255).astype(np.uint8)).save(f'v6A/{g:04d}.jpg',quality=95); g+=1
print(g/FPS, [n for n,_ in segs])
