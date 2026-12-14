#!/usr/bin/env python3
"""Explicit, bounded release discovery for the built-in MosDNS stage-only entry."""
import json,re,sys,subprocess
REPO="yuanyunxing-crypto/tgeek-mosdns"
TAG=re.compile(r"v[0-9]+(?:\.[0-9]+){2}(?:-[A-Za-z0-9]+)*")
def candidates(releases):
    out=[]
    for r in releases:
        if not isinstance(r,dict) or r.get("draft"):continue
        tag=r.get("tag_name","")
        if not isinstance(tag,str) or not TAG.fullmatch(tag):continue
        name="TGEEK-MosDNS-"+tag[1:]+".tar.gz"
        url="https://github.com/"+REPO+"/releases/download/"+tag+"/"+name
        assets=[a for a in r.get("assets",[]) if isinstance(a,dict) and a.get("name")==name and a.get("browser_download_url")==url and a.get("state")=="uploaded"]
        if len(assets)!=1:continue
        a=assets[0]; digest=a.get("digest") or ""
        if not re.fullmatch(r"sha256:[0-9a-f]{64}",digest):continue
        if not isinstance(a.get("size"),int) or not 0<a["size"]<=32*1024*1024:continue
        out.append(dict(tag=tag,preview=bool(r.get("prerelease")),name=name,url=url,sha=digest[7:]))
    return out
def discover():
    # Fixed public API origin; no caller-supplied URL, no redirects or credentials.
    raw=subprocess.check_output(["curl","-q","--fail","--silent","--show-error","--proto","=https","--connect-timeout","5","--max-time","12","--max-filesize","2097152","-H","Accept: application/vnd.github+json","https://api.github.com/repos/"+REPO+"/releases?per_page=30"],timeout=15)
    if len(raw)>2097152:raise ValueError("oversized response")
    data=json.loads(raw)
    if not isinstance(data,list):raise ValueError("invalid release response")
    return candidates(data)
def select(rows,tag):
    if tag=="stable":return next((r for r in rows if not r["preview"]),None)
    return next((r for r in rows if r["tag"]==tag),None)
def main():
    args=sys.argv[1:]
    rows=discover()
    if args==["list"]:
        print(json.dumps(rows,ensure_ascii=False));return
    if len(args)==3 and args[0]=="asset" and args[1] in ("24.10","25.12") and (args[2]=="stable" or TAG.fullmatch(args[2])):
        r=select(rows,args[2])
        if not r:raise ValueError("selected release has no verified archive")
        print("|".join(["mosdns",args[1],"*","*","*","*","stage",r["name"],r["url"],r["sha"]]));return
    raise ValueError("invalid request")
if __name__=="__main__":
    try:main()
    except Exception:sys.exit("MosDNS release discovery failed; check GitHub API, rate limit or asset digest. No installation performed.")
