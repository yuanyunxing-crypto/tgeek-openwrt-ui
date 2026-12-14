#!/usr/bin/env python3
"""On-demand MosDNS release discovery with pinned offline fallback."""
import json,re,sys,subprocess
REPO="yuanyunxing-crypto/tgeek-mosdns"
TAG=re.compile(r"v[0-9]+(?:\.[0-9]+){2}(?:-[A-Za-z0-9]+)*")
# GitHub release asset SHA256 values verified against the repository metadata
# on 2026-12-14. No API, cache or writable configuration required.
PINNED=(
    ("v2.2.4-r3-rc2",True,"1f382ae5db7dd0c18d22bd43b17bf3982003a0225a3b7e1a25755c814a0b604a"),
    ("v2.2.4-r2",True,"95ea83447bd423f8bd2e092acc83dbace5250fe6eda6edab2e5d98fb711651af"),
    ("v2.2.3",False,"6413112e5fb5ddb764e115392d913b0d97a10efabdb23ea0833f060d61586c0b"),
)
def location(tag):
    name="TGEEK-MosDNS-"+tag[1:]+".tar.gz"
    return name,"https://github.com/"+REPO+"/releases/download/"+tag+"/"+name
def local_rows():
    return [dict(tag=tag,preview=preview,name=location(tag)[0],url=location(tag)[1],sha=sha) for tag,preview,sha in PINNED]
def candidates(releases):
    out=[];seen=set()
    for r in releases:
        if not isinstance(r,dict) or r.get("draft"):continue
        tag=r.get("tag_name","")
        if not isinstance(tag,str) or not TAG.fullmatch(tag) or tag in seen:continue
        name,url=location(tag)
        entries=r.get("assets")
        if not isinstance(entries,list):continue
        assets=[a for a in entries if isinstance(a,dict) and a.get("name")==name and a.get("browser_download_url")==url and a.get("state")=="uploaded"]
        if len(assets)!=1:continue
        a=assets[0];digest=a.get("digest") or ""
        if not isinstance(digest,str) or not re.fullmatch(r"sha256:[0-9a-f]{64}",digest):continue
        if not isinstance(a.get("size"),int) or not 0<a["size"]<=32*1024*1024:continue
        # Never silently accept a changed digest for an already pinned release.
        known=next((x for x in PINNED if x[0]==tag),None)
        if known and known[2]!=digest[7:]:continue
        preview=bool(r.get("prerelease")) or bool(known and known[1]) or bool(re.search(r"-(?:rc|alpha|beta|preview)[0-9]*($|-)",tag,re.I))
        out.append(dict(tag=tag,preview=preview,name=name,url=url,sha=digest[7:]))
        seen.add(tag)
    return out
class DiscoveryError(Exception):pass
def discover():
    # Fixed HTTPS origin, no caller-supplied URL, redirects, credentials or cron.
    args=["curl","-q","--silent","--show-error","--proto","=https","--connect-timeout","5","--max-time","10","--max-filesize","2097152","-H","Accept: application/vnd.github+json","--write-out","\n%{http_code}","https://api.github.com/repos/"+REPO+"/releases?per_page=30"]
    try:r=subprocess.run(args,capture_output=True,timeout=12)
    except subprocess.TimeoutExpired:raise DiscoveryError("GitHub API 查询超时")
    except OSError:raise DiscoveryError("curl 无法执行")
    if r.returncode:
        reasons={6:"DNS 解析失败",7:"HTTPS 连接失败",28:"连接或响应超时",35:"TLS 握手失败",60:"TLS 证书验证失败",63:"响应超过大小限制"}
        raise DiscoveryError("GitHub API: "+reasons.get(r.returncode,"curl 执行失败")+" (curl "+str(r.returncode)+")")
    raw,sep,code=r.stdout.rpartition(b"\n")
    if not sep or code!=b"200":
        status=code.decode("ascii","ignore") if re.fullmatch(rb"[0-9]{3}",code) else "unknown"
        raise DiscoveryError("GitHub API HTTP "+status+("，可能限流或访问受限" if status in ("403","429") else ""))
    if len(raw)>2097152:raise DiscoveryError("GitHub API 响应过大")
    try:data=json.loads(raw)
    except (ValueError,UnicodeError):raise DiscoveryError("GitHub API 返回非有效 JSON")
    if not isinstance(data,list):raise DiscoveryError("GitHub API 返回格式异常")
    rows=candidates(data)
    if not rows:raise DiscoveryError("GitHub API 无匹配归档或有效 SHA256")
    if not any(not x["preview"] for x in rows):raise DiscoveryError("GitHub API 未返回可校验的正式版")
    return rows
def resolve():
    try:return dict(source="online",reason="",rows=discover())
    except DiscoveryError as e:return dict(source="local",reason=str(e),rows=local_rows())
def select(rows,tag):
    if tag=="stable":return next((r for r in rows if not r["preview"]),None)
    return next((r for r in rows if r["tag"]==tag),None)
def main():
    args=sys.argv[1:]
    if args==["local-list"]:
        print(json.dumps(dict(source="local",reason="内置版本列表（不联网）",rows=local_rows()),ensure_ascii=False));return
    if args==["list"]:
        print(json.dumps(resolve(),ensure_ascii=False));return
    if len(args)==3 and args[0]=="asset" and args[1] in ("24.10","25.12") and (args[2]=="stable" or TAG.fullmatch(args[2])):
        info=resolve()
        if info["source"]=="local":print("MosDNS: 使用内置版本列表；"+info["reason"],file=sys.stderr)
        r=select(info["rows"],args[2])
        if not r:raise DiscoveryError("所选版本没有可校验归档；未自动切换版本")
        print("MosDNS: "+r["tag"]+" ("+info["source"]+")",file=sys.stderr)
        print("|".join(["mosdns",args[1],"*","*","*","*","stage",r["name"],r["url"],r["sha"]]));return
    raise DiscoveryError("无效的 MosDNS 版本查询参数")
if __name__=="__main__":
    try:main()
    except DiscoveryError as e:sys.exit(str(e)+"；未执行安装")
    except Exception:sys.exit("MosDNS 查询程序内部异常；未执行安装")
