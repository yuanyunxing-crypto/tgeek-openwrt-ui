#!/usr/bin/env python3
"""Extract only allowlisted package files from digest-pinned release archives."""
import sys, re, tarfile, shutil
from pathlib import Path, PurePosixPath
def main():
    source, dest, app, ext, locale = sys.argv[1:]
    names={"nikki":["mihomo-meta","nikki","luci-app-nikki"],"mosdns-base":["mosdns","geo2txt","v2ray-geoip","v2ray-geosite","luci-app-mosdns"],"oaf":["kmod-oaf","appfilter"]}[app]
    optional={"nikki":"luci-i18n-nikki-zh-cn","mosdns-base":"luci-i18n-mosdns-zh-cn"}.get(app)
    allowed=names+([optional] if optional and locale=="zh-cn" else [])
    found={}
    total=0
    with tarfile.open(source,"r:gz") as archive:
        for member in archive:
            name=PurePosixPath(member.name).name
            if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._+-]*",name):continue
            candidates=[p for p in allowed if (name.startswith(p+"_") if ext=="ipk" else re.match(re.escape(p)+r"-[0-9]",name)) and name.endswith("."+ext)]
            if not candidates:continue
            pkg=max(candidates,key=len)
            if not member.isfile() or pkg in found or member.size<=0 or member.size>120_000_000:raise ValueError("Invalid package member: "+name)
            total+=member.size
            if total>200_000_000 or shutil.disk_usage(dest).free<member.size+32*1024*1024:raise ValueError("Insufficient temporary storage")
            target=Path(dest)/name
            with archive.extractfile(member) as src,target.open("xb") as out:shutil.copyfileobj(src,out)
            found[pkg]=str(target)
    if not set(names).issubset(found):raise ValueError("Missing package(s): "+str(set(names)-set(found)))
    for pkg in allowed:
        if pkg in found:print(found[pkg])
if __name__=="__main__":main()
