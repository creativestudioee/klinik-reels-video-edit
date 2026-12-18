import numpy as np, os, sys
from PIL import Image
from scipy import ndimage as nd
from concurrent.futures import ProcessPoolExecutor
def clean(args):
    d,i=args
    fr=np.asarray(Image.open(f"{d}/{i:04d}.jpg").resize((1080,1920)),dtype=np.int16)
    m=np.asarray(Image.open(f"{d}_m/{i:04d}.png").convert("L"),dtype=np.float32)/255
    ms=np.asarray(Image.fromarray((m*255).astype(np.uint8)).resize((1080,1920)),dtype=np.float32)/255
    R,G,B=fr[...,0],fr[...,1],fr[...,2]
    green=(G>R+20)&(G>B+6)
    green=nd.binary_dilation(green,iterations=3)
    b=(ms>0.5)&~green
    lab,n=nd.label(b)
    if n>1:
        sz=nd.sum(b,lab,range(1,n+1)); b=lab==(1+int(np.argmax(sz)))
    b=nd.binary_fill_holes(b)
    keep=nd.binary_dilation(b,iterations=4)  # allow soft edge near the body only
    keep=np.asarray(Image.fromarray(keep.astype(np.uint8)*255).resize((2160,3840),Image.BILINEAR),dtype=np.float32)/255
    holes=np.asarray(Image.fromarray(b.astype(np.uint8)*255).resize((2160,3840),Image.BILINEAR),dtype=np.float32)/255
    out=np.maximum(m,holes*(holes>0.99))*keep
    return out.astype(np.float16)
def run(d,cuts,outd):
    fs=sorted(int(f[:4]) for f in os.listdir(d) if f.endswith(".jpg"))
    with ProcessPoolExecutor(6) as ex: ms=list(ex.map(clean,[(d,i) for i in fs]))
    os.makedirs(outd,exist_ok=True)
    seg=[0]*len(fs)
    for k,i in enumerate(fs): seg[k]=sum(1 for c in cuts if i>=c)
    for k in range(len(fs)):
        acc=ms[k].astype(np.float32)*0.5; w=0.5
        for dk,wt in ((-1,0.25),(1,0.25)):
            j=k+dk
            if 0<=j<len(fs) and seg[j]==seg[k]: acc+=ms[j].astype(np.float32)*wt; w+=wt
        a=acc/w
        # erode ~2px then feather ~2.5px
        a=nd.grey_erosion(a,size=(5,5))
        a=nd.gaussian_filter(a,2.5)
        a=np.clip((a-0.04)/0.92,0,1)
        Image.fromarray((a*255+0.5).astype(np.uint8)).save(f"{outd}/{fs[k]:04d}.png")
    print(d,len(fs))
if __name__=="__main__":
    run("mA",[100],"mA_r")
    run("mB",[7,58],"mB_r")
