#!/usr/bin/env python3
"""Extract only allowlisted package files from digest-pinned release archives."""
import sys, re, tarfile, shutil, subprocess, io
from pathlib import Path, PurePosixPath
def main():
    source, dest, app, ext, locale = sys.argv[1:]
    names={"nikki":["mihomo-meta","nikki","luci-app-nikki"],"mosdns-base":["mosdns","geo2txt","v2ray-geoip","v2ray-geosite","luci-app-mosdns"],"oaf":["kmod-oaf","appfilter"]}[app]
    optional={"nikki":"luci-i18n-nikki-zh-cn","mosdns-base":"luci-i18n-mosdns-zh-cn"}.get(app)
    allowed=names+([optional] if optional and (locale=="zh-cn" or app=="mosdns-base") else [])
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
    if app=="mosdns-base" and optional not in found:raise ValueError("Missing required Chinese MosDNS translation")
    if not set(names).issubset(found):raise ValueError("Missing package(s): "+str(set(names)-set(found)))
    for pkg in allowed:
        if pkg in found:print(found[pkg])
def kernel_check():
    pm,kernel,directory=sys.argv[2:]
    ext="apk" if pm=="apk" else "ipk"
    files=list(Path(directory).glob("kmod-oaf*."+ext))
    if len(files)!=1:raise ValueError("Missing or ambiguous OAF kernel module")
    if pm=="apk":
        metadata=subprocess.check_output(["apk","adbdump",str(files[0])],text=True)
        required=re.findall(r"\bkernel\s*=\s*([^\s,\]'\"#]+)",metadata)
        installed=subprocess.check_output(["apk","list","--installed","--manifest","kernel"],text=True).strip().split()[1:]
    else:
        raw=files[0].read_bytes()
        if raw.startswith(b"!<arch>\n"):
            offset=8
            while offset+60<=len(raw):
                header=raw[offset:offset+60]; length=int(header[48:58])
                if header[:16].decode().strip().rstrip("/")=="control.tar.gz":
                    data=raw[offset+60:offset+60+length];break
                offset+=60+length+length%2
            else:raise ValueError("No IPK control archive")
        else:
            with tarfile.open(files[0]) as outer:
                member=next(m for m in outer if m.name.lstrip("./")=="control.tar.gz")
                data=outer.extractfile(member).read()
        with tarfile.open(fileobj=io.BytesIO(data)) as inner:
            member=next(m for m in inner if m.name.lstrip("./")=="control")
            metadata=inner.extractfile(member).read().decode()
        required=re.findall(r"\bkernel\s*\(=\s*([^ )]+)\)",metadata)
        installed=re.findall(r"^Version: (\S+)$",subprocess.check_output(["opkg","status","kernel"],text=True),re.M)
    if len(required)!=1 or required!=installed or not required[0].startswith(kernel):
        raise ValueError("OAF kernel ABI mismatch; no forced installation")
    print("OAF kernel ABI verified: "+required[0])
if __name__=="__main__":
    if len(sys.argv)>1 and sys.argv[1]=="--kernel":kernel_check()
    else:main()
