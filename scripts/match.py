"""Shortlist original photo transforms for fixed, open emblem paths. No image or path is edited."""
import argparse,json
from pathlib import Path
import numpy as np
import cv2

N=25

def resample(points):
    p=np.asarray(points,dtype=float)
    if p.ndim!=2 or p.shape[1]!=2 or len(p)<2:raise ValueError("expected Nx2 open polyline")
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    if d[-1]<1:raise ValueError("degenerate line")
    return np.interp(np.linspace(0,d[-1],N),d,p[:,0]+1j*p[:,1])

def candidates(im):
    # Search at reduced resolution and report the camera in original photo pixels.
    h,w=im.shape[:2]
    factor=min(1.,920/max(w,h))
    b=cv2.resize(im,None,fx=factor,fy=factor,interpolation=cv2.INTER_AREA) if factor<1 else im
    b=cv2.GaussianBlur(b,(5,5),1)
    edges=cv2.Canny(b,28,66,L2gradient=True)
    batch=[];count=0
    for c in cv2.findContours(edges,cv2.RETR_LIST,cv2.CHAIN_APPROX_NONE)[0]:
        if len(c)<23:continue
        p=c[:,0,:].astype(float)
        d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
        m=int(d[-1])
        if m<28:continue
        z=np.interp(np.arange(m),d,p[:,0]+1j*p[:,1])
        z=np.r_[z,z[:420]]
        for length in [16,23,33,47,67,94,132,187,263,372]:
            if length*1.4>m:break
            idx=np.arange(0,m,max(3,length//14))[:,None]+np.linspace(0,length-1,N).round().astype(int)
            q=z[idx]
            q=q[abs(q[:,0]-q[:,-1])>length*.52]
            if not len(q):continue
            batch.append(q);count+=len(q)
            if count>8000:
                yield (np.vstack(batch)+.5+.5j)/factor
                batch=[];count=0
    if batch:yield (np.vstack(batch)+.5+.5j)/factor

def scan(photo,curves,screen,max_rotation,max_scale):
    data=cv2.imdecode(np.fromfile(str(photo),np.uint8),cv2.IMREAD_COLOR|cv2.IMREAD_IGNORE_ORIENTATION)
    if data is None:raise ValueError("unreadable image "+str(photo))
    h,w=data.shape[:2];x,y=np.asarray(screen)*.5
    best=[None]*len(curves)
    dst=curves.mean(axis=1);centered=curves-dst[:,None]
    power=(abs(centered)**2).mean(axis=1)
    for rows in candidates(data):
        p=np.vstack([rows,rows[:,::-1]])
        means=p.mean(axis=1);p-=means[:,None]
        denom=(abs(p)**2).mean(axis=1)
        dot=np.einsum('ij,kj->ik',p.conj(),centered)/N
        for k,target in enumerate(dst):
            s=dot[:,k]/denom
            scale=abs(s);angle=abs(np.angle(s,deg=True))
            valid=(scale>1e-6)&(scale<=max_scale)&(angle<=max_rotation)
            if not valid.any():continue
            m=means+(x+1j*y-target)/np.where(valid,s,1)
            dx=(x*abs(s.real)+y*abs(s.imag))/np.maximum(1e-9,scale**2)
            dy=(y*abs(s.real)+x*abs(s.imag))/np.maximum(1e-9,scale**2)
            valid&=(np.minimum(m.real,w-m.real)>=dx+1)&(np.minimum(m.imag,h-m.imag)>=dy+1)
            if not valid.any():continue
            rms=np.sqrt(np.maximum(0,power[k]-abs(s)**2*denom))
            cost=rms+.035*angle+.15*scale+.62*np.maximum(0,scale-3)
            i=int(np.argmin(np.where(valid,cost,np.inf)))
            if best[k] and best[k]["score"]<=cost[i]:continue
            a=s[i];t=target-a*means[i]
            best[k]=dict(photo=str(photo),size=[w,h],score=float(cost[i]),rms_px=float(rms[i]),
                         rotation=float(np.angle(a,deg=True)),scale=float(scale[i]),
                         matrix=[[float(a.real),float(-a.imag),float(t.real)],[float(a.imag),float(a.real),float(t.imag)]])
    return best

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("job",type=Path);ap.add_argument("photos",type=Path);ap.add_argument("out",type=Path)
    ap.add_argument("--rotation",type=float,default=15)
    ap.add_argument("--scale",type=float,default=6)
    a=ap.parse_args();cv2.setNumThreads(1)
    spec=json.loads(a.job.read_text(encoding="utf-8-sig"))
    curves=np.array([resample(row["points"]) for row in spec["lines"]])
    results=[[] for _ in curves]
    for photo in sorted(a.photos.iterdir()):
        if photo.suffix.lower() not in (".jpg",".png",".jpeg",".webp",".bmp"):continue
        for i,r in enumerate(scan(photo,curves,spec["screen"],a.rotation,a.scale)):
            if r:results[i].append(r)
    with a.out.open("x",encoding="utf-8") as f:
        json.dump([sorted(r,key=lambda x:x["score"])[:6] for r in results],f,ensure_ascii=False,indent=2)
    print("Candidate counts by path:",list(map(len,results)))
