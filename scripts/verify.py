"""Check a decoded master against completed light paths, including frames around cuts."""
import argparse,json
from pathlib import Path
import cv2,numpy as np

def samples(line):
    p=np.asarray(line,float)
    if p.ndim!=2 or p.shape[1]!=2 or len(p)<2:raise ValueError("expected polyline")
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    if d[-1]<2:raise ValueError("path too short")
    q=np.linspace(.04*d[-1],.96*d[-1],max(3,int(d[-1]/5)))
    return np.vstack([np.interp(q,d,v) for v in p.T]).T

def verify(movie,spec):
    cap=cv2.VideoCapture(str(movie))
    if not cap.isOpened():raise ValueError("video unavailable")
    w,h=spec["screen"]
    lines=sorted(spec["lines"],key=lambda x:x["held_from"])
    points=[samples(row["points"]) for row in lines]
    xy=np.vstack(points).round().astype(int)
    if (xy.min()<0 or (xy[:,0]>=w).any() or (xy[:,1]>=h).any()):raise ValueError("point outside frame")
    starts=np.r_[0,np.cumsum([len(p)for p in points])]
    rate=cap.get(cv2.CAP_PROP_FPS)
    worst=[dict(coverage=1.,frame=None) for p in points]
    f=0
    if not 0<=lines[0]["held_from"]<=lines[-1]["held_from"]<spec["until"]<=spec["frames"]:raise ValueError("invalid frames")
    while True:
        ok,frame=cap.read()
        if not ok:break
        if frame.shape[:2]!=(h,w):raise ValueError("wrong size")
        if lines[0]["held_from"]<=f<spec["until"]:
            v=frame[xy[:,1],xy[:,0]].min(axis=1)>=spec.get("threshold",170)
            for j,line in enumerate(lines):
                if f<line["held_from"]:break
                a,b=starts[j:j+2]
                ratio=float(v[a:b].mean())
                if ratio<worst[j]["coverage"]:worst[j]=dict(coverage=ratio,frame=f)
        f+=1
    cap.release()
    return dict(frames=f,fps=rate,complete=f==spec["frames"] and abs(rate-spec["fps"])<.01,
                worst_by_line=worst,review=[i for i,v in enumerate(worst)if v["coverage"]<spec.get("warn",.94)])

if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("movie",type=Path)
    ap.add_argument("spec",type=Path)
    ap.add_argument("report",type=Path)
    a=ap.parse_args()
    stats=verify(a.movie,json.loads(a.spec.read_text(encoding="utf-8-sig")))
    with a.report.open("x",encoding="utf-8") as f:json.dump(stats,f,indent=2)
    print(stats["frames"],stats["fps"],"review",stats["review"])
    if not stats["complete"]:raise SystemExit(2)
