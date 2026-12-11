#!/usr/bin/env python3
import sys,tarfile,shutil,subprocess,os
from pathlib import Path,PurePosixPath
src,work=sys.argv[1:]
dest=Path(work)/"verified-script"
dest.mkdir(mode=0o700)
required={"install.sh","install.py","repair.sh","verify.sh","rollback.sh","backup.sh"}
found=set()
with tarfile.open(src,"r:gz") as archive:
    for m in archive:
        path=PurePosixPath(m.name)
        if path.is_absolute() or ".." in path.parts:raise ValueError("Unsafe archive")
        if path.name not in required or len(path.parts)>2:continue
        if not m.isfile() or m.size>2*1024*1024 or path.name in found:raise ValueError("Invalid script member")
        with archive.extractfile(m) as inp,(dest/path.name).open("xb") as out:shutil.copyfileobj(inp,out)
        found.add(path.name)
if found!=required:raise ValueError("Missing script files: "+str(required-found))
env=dict(os.environ,DOCKER_HOST="unix:///var/run/docker.sock")
env.pop("DOCKER_CONTEXT",None)
def run(*args):subprocess.run(args,cwd=dest,env=env,check=True,stdin=subprocess.DEVNULL)
version=subprocess.check_output(["docker","version","--format","{{.Server.Version}}"],env=env,text=True).strip()
if version!="29.6.1":raise ValueError("Requires Docker 29.6.1; installed "+version)
run("sh","install.sh")
run("sh","install.sh","--apply")
run("sh","verify.sh")
run("fw4","check")
print("Firewall Fix V1.1.3 installed and verified")
