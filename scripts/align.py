"""Fit each photograph to fixed screen coordinates without moving any ink."""
from pathlib import Path
import argparse,json,math

def fit(row,screen):
    src=row["source"]
    dst=row["target"]
    if len(src)!=len(dst) or len(src)<2:raise ValueError("supply 2 or more matched point pairs")
    n=len(src)
    a=[complex(*xy) for xy in src]
    b=[complex(*xy) for xy in dst]
    x,y=sum(a)/n,sum(b)/n
    den=sum(abs(z-x)**2 for z in a)
    if den<1e-10:raise ValueError("degenerate source")
    s=sum((p-x).conjugate()*(q-y) for p,q in zip(a,b))/den
    if abs(s)<1e-8:raise ValueError("degenerate target")
    t=y-s*x
    err=[abs(s*p+t-q) for p,q in zip(a,b)]
    W,H=screen
    w,h=row["size"]
    corners=[(p-t)/s for p in (0,W,W+1j*H,1j*H)]
    margin=min(min(p.real,p.imag,w-p.real,h-p.imag) for p in corners)*abs(s)
    return dict(photo=row["photo"],matrix=[[s.real,-s.imag,t.real],[s.imag,s.real,t.imag]],
                scale=abs(s),rotation=math.degrees(math.atan2(s.imag,s.real)),
                rms_px=math.sqrt(sum(v*v for v in err)/n),max_px=max(err),
                covers_frame=margin>=-1e-5,corner_margin_px=margin)

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("input",type=Path)
    p.add_argument("output",type=Path)
    a=p.parse_args()
    job=json.loads(a.input.read_text(encoding="utf-8-sig"))
    rows=[fit(row,job["screen"]) for row in job["shots"]]
    with a.output.open("x",encoding="utf-8") as f:
        json.dump(rows,f,ensure_ascii=False,indent=2,allow_nan=False)
    for r in rows:
        print(r["photo"],"max %.2f px"%r["max_px"],"full" if r["covers_frame"] else "recrop required")
