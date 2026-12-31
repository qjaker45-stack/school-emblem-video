"""Index the chosen university's public pages. Save only explicitly selected images."""
import argparse, hashlib, json, re, socket, ipaddress
from pathlib import Path
from urllib.parse import urlsplit, urljoin, urldefrag
from io import BytesIO
import requests
from bs4 import BeautifulSoup
from PIL import Image

def checked(url, domains):
    u = urlsplit(url)
    host = u.hostname or ""
    if u.scheme not in ("https","http") or u.port not in (None,80,443) or u.username or u.password:
        raise ValueError("unsupported URL")
    if not any(host == d or host.endswith("."+d) for d in domains):
        raise ValueError("unconfirmed domain " + host)
    return host

def fetch(url, domains, limit, page=None):
    for _ in range(5):
        host = checked(url, domains)
        if not all(ipaddress.ip_address(h[4][0]).is_global for h in socket.getaddrinfo(host,None)):
            raise ValueError("non-public address")
        headers = {"Referer":page} if page else {}
        with requests.get(url,headers=headers,timeout=(6,18),stream=True,allow_redirects=False) as r:
            if r.is_redirect:
                url = urljoin(url, r.headers["Location"])
                continue
            r.raise_for_status()
            data = bytearray()
            for chunk in r.iter_content(65536):
                if len(data)+len(chunk)>limit:
                    raise ValueError("download too large")
                data.extend(chunk)
            return bytes(data),url
    raise ValueError("redirect limit")

def index(school,domains,pages):
    result = dict(school=school,domains=domains,pages=[],items=[],errors=[])
    seen = set()
    for page in pages:
        try:
            raw,base=fetch(page,domains,5_000_000)
            soup=BeautifulSoup(raw,"html.parser")
            info=dict(url=base,title=soup.title.get_text(strip=True) if soup.title else "",sha256=hashlib.sha256(raw).hexdigest())
            result["pages"].append(info)
            for e in soup.select("img,source,a[href],[style*=url]"):
                label=" ".join(filter(None,[e.get("title"),e.get("alt"),e.get_text(strip=True)[:70]]))
                refs=[e.get(k) for k in ("data-original","data-src","data-lazy-src","src","href")]
                refs.extend(v.split()[0] for v in e.get("srcset","").split(",") if v.strip())
                refs+=re.findall(r"""url\(['"]?([^'")]+)""",e.get("style",""))
                for ref in filter(None,refs):
                    link=urldefrag(urljoin(base,ref.strip())).url
                    if link in seen:continue
                    try:checked(link,domains)
                    except ValueError:continue
                    suffix=Path(urlsplit(link).path).suffix.lower()
                    if suffix in (".mp3",".mp4",".m4a",".wav",".ogg",".mid",".flac",".aac",".webm",".mov"):continue
                    if suffix in (".svg",".pdf",".ai",".eps",".zip",".rar",".7z",".cdr"):kind="reference"
                    elif suffix in (".png",".jpg",".jpeg",".webp",".avif",".bmp") or e.name=="img":kind="image"
                    elif e.name=="a" and re.search("校园|校门|校徽|校训|校标|风光|风景|标识|视觉|下载|图集|影像",label):kind="page"
                    else:continue
                    seen.add(link)
                    result["items"].append(dict(id=len(seen),kind=kind,page=base,url=link,label=label[:130]))
        except Exception as exc:result["errors"].append([page,str(exc)[:220]])
    return result

def acquire(info,ids,out):
    if len(ids)>40:raise ValueError("Select up to 40 photos at a time")
    log=[]
    exts={"JPEG":"jpg","PNG":"png","WEBP":"webp","BMP":"bmp","AVIF":"avif"}
    for num in ids:
        item=next(x for x in info["items"] if x["id"]==num)
        row=dict(item)
        try:
            if item["kind"]!="image":raise ValueError("select a raster image")
            raw,final=fetch(item["url"],info["domains"],26_000_000,item["page"])
            with Image.open(BytesIO(raw)) as im:
                ext=exts[im.format]
                if im.width*im.height>65_000_000 or getattr(im,"is_animated",False):raise ValueError("image limits")
                row.update(width=im.width,height=im.height)
                im.verify()
            sig=hashlib.sha256(raw).hexdigest()
            name=f"{num:03d}-{sig[:12]}.{ext}"
            dest=out/name
            if not dest.exists():
                with dest.open("xb") as stream:stream.write(raw)
            if hashlib.sha256(dest.read_bytes()).hexdigest()!=sig:raise ValueError("existing file differs")
            row.update(file=name,final_url=final,sha256=sig)
        except Exception as exc:row["error"]=str(exc)[:220]
        log.append(row)
    return dict(school=info["school"],items=log)

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",type=Path,required=True)
    ap.add_argument("--school")
    ap.add_argument("--domain",action="append")
    ap.add_argument("--page",action="append")
    ap.add_argument("--index",type=Path)
    ap.add_argument("--ids",type=int,nargs="+")
    a=ap.parse_args()
    if a.index and a.ids:
        data=json.loads(a.index.read_text(encoding="utf-8-sig"))
        mode="images"
    elif a.school and a.domain and a.page:mode="index"
    else:ap.error("use --school --domain --page or --index --ids")
    a.out.mkdir(exist_ok=False,parents=True)
    result=index(a.school,a.domain,a.page) if mode=="index" else acquire(data,a.ids,a.out)
    (a.out/(mode+".json")).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    for row in result["items"]:
        print(row["id"],row.get("file",row["kind"]),row["label"][:28],row.get("error",row["url"][-78:]))
    for error in result.get("errors",[]):print("ERROR",error)
    if not result["items"] or any("error" in r for r in result["items"]) or result.get("errors"):raise SystemExit(2)

if __name__=="__main__":main()
