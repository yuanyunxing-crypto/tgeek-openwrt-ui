#!/usr/bin/env python3
"""Automatic, bounded, read-only SNMP endpoint-port rates; no topology writes."""
import concurrent.futures, fcntl, hashlib, ipaddress, json, os, re, shutil
import subprocess, tempfile, time
from pathlib import Path
DIR=Path("/tmp/tgeek-panel/traffic")
CONFIG=Path("/etc/tgeek-panel/switches.json")
CAP=131072
IF=".1.3.6.1.2.1.2.2.1"
X=".1.3.6.1.2.1.31.1.1.1"
MAP=".1.3.6.1.2.1.17.1.4.1.2"
FDB=".1.3.6.1.2.1.17.4.3.1"
QFDB=".1.3.6.1.2.1.17.7.1.2.2.1"
UP=".1.3.6.1.2.1.1.3"
MAC=re.compile(r"[0-9a-f]{2}(?::[0-9a-f]{2}){5}")
TOKEN=re.compile(r"[A-Za-z0-9_.@+/\-=:%]+")
PORT=re.compile(r"[A-Za-z0-9_.:/%\-]+")
class Unavailable(Exception):pass
def read_limit(path,cap):
    with open(path,"rb") as f:
        data=f.read(cap+1)
    if len(data)>cap:raise Unavailable()
    return data
def uptime():
    return float(Path("/proc/uptime").read_text().split()[0])
def atomic(path,data):
    fd,tmp=tempfile.mkstemp(prefix="."+path.name+".",dir=path.parent)
    try:
        with os.fdopen(fd,"w",encoding="utf-8") as f:f.write(data)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp):os.unlink(tmp)
def normalize(raw):
    rows=json.loads(raw)
    if not isinstance(rows,list):raise Unavailable()
    out=[];seen=set()
    for row in rows[:4]:
        if not isinstance(row,dict) or row.get("enabled") is False:continue
        ver=row.get("version","2c")
        if ver not in ("2c","3"):continue
        try:addr=str(ipaddress.IPv4Address(row.get("address","")))
        except ValueError:continue
        ports=row.get("terminal_ports",[])
        if isinstance(ports,str):ports=re.split(r"[,;\r\n]",ports)
        if not isinstance(ports,list) or len(ports)>32:continue
        ports={s.strip().lower() for s in ports if isinstance(s,str) and len(s.strip())<=64 and PORT.fullmatch(s.strip())}
        if addr in seen:continue
        def token(key,low,high):
            s=row.get(key)
            if not isinstance(s,str) or not low<=len(s)<=high or not TOKEN.fullmatch(s):raise Unavailable()
            return s
        try:
            if ver=="2c":auth="defVersion 2c\ndefCommunity "+token("community",1,128)+"\n"
            else:auth="defVersion 3\ndefSecurityName "+token("username",1,32)+"\ndefSecurityLevel authPriv\ndefAuthType SHA\ndefPrivType AES\ndefAuthPassphrase "+token("password",8,128)+"\ndefPrivPassphrase "+token("privacy_password",8,128)+"\n"
        except Unavailable:continue
        seen.add(addr);out.append((addr,ver,ports,auth))
    return out
def parse_walk(raw,root):
    out={}
    for line in raw.decode("utf-8","strict").splitlines():
        m=re.fullmatch(r"(\.?[0-9.]+)\s*=\s*(.+)",line.strip())
        if not m:
            if line.strip():raise Unavailable()
            continue
        oid="."+m[1].lstrip(".");value=m[2]
        if oid!=root and not oid.startswith(root+"."):raise Unavailable()
        if value.startswith(("No Such Object","No Such Instance","No more variables","End of MIB")):continue
        if oid in out:raise Unavailable()
        out[oid]=value
    return out
def number(value,kind=None):
    if not isinstance(value,str):raise Unavailable()
    if kind:
        if not value.startswith(kind+":"):raise Unavailable()
        value=value[len(kind)+1:].strip()
    else:value=re.sub(r"^(?:INTEGER|Gauge32|Unsigned32|Timeticks|Counter32):\s*","",value)
    m=re.fullmatch(r"(\d+)",value) or re.fullmatch(r"\((\d+)\)(?: .*)?",value) or re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*\((\d+)\)",value)
    if not m:raise Unavailable()
    n=int(m[1])
    if not 0<=n<2**64:raise Unavailable()
    return n
def string(v):
    return v.removeprefix("STRING:").strip().strip('"').lower() if isinstance(v,str) else ""
def col(table,root,n):
    prefix=root+"."+str(n)+"."
    return {oid[len(prefix):]:v for oid,v in table.items() if oid.startswith(prefix)}
def fdb_members(tables,mapping):
    members={};locations={};learned=set()
    for root,table in tables:
        ports=col(table,root,2);states=col(table,root,3)
        if set(ports)!=set(states):raise Unavailable()
        for suffix,val in ports.items():
            nums=suffix.split(".")
            if not all(x.isdecimal() for x in nums):raise Unavailable()
            # Accept a nonstandard flat Q-FDB index only when corroborated
            # by the complete classic BRIDGE table; never infer a VLAN.
            if root==QFDB and len(nums)==6:
                classic=next((data for base,data in tables if base==FDB),{})
                if (FDB+".2."+suffix not in classic or FDB+".3."+suffix not in classic
                    or number(classic[FDB+".2."+suffix])!=number(val)
                    or number(classic[FDB+".3."+suffix])!=number(states[suffix])):
                    raise Unavailable("nonstandard Q-FDB index conflicts with BRIDGE FDB")
            elif len(nums)!=(7 if root==QFDB else 6):
                raise Unavailable("unsupported FDB index")
            octets=list(map(int,nums[-6:]))
            if any(x>255 for x in octets):raise Unavailable()
            if octets[0]&1 or not any(octets):continue
            mac=":".join("%02x"%x for x in octets)
            status=number(states[suffix]);bp=number(val)
            if status not in (1,2,3,4,5):raise Unavailable()
            if status in (2,4) or bp==0:continue
            idx=mapping.get(bp)
            # Unknown bridge port: cannot establish exclusivity for this MAC.
            if idx is None:raise Unavailable()
            members.setdefault(idx,set()).add(mac)
            locations.setdefault(mac,set()).add(idx)
            if status==3:learned.add((idx,mac))
    return {idx:next(iter(ms)) for idx,ms in members.items()
            if len(ms)==1 and len(locations[next(iter(ms))])==1 and (idx,next(iter(ms))) in learned}
def candidates(addr,wanted,ift,xt,bridge,fdb,qfdb,clock,at,blocked_macs,blocked_ports,known_macs=None):
    mapping={}
    for oid,val in bridge.items():
        suffix=oid[len(MAP)+1:]
        if not suffix.isdecimal():raise Unavailable()
        bp=int(suffix);idx=number(val)
        if bp>0 and idx>0:mapping[bp]=idx
    if not mapping:raise Unavailable()
    unique=fdb_members([(FDB,fdb),(QFDB,qfdb)],mapping)
    names={}
    for idx in set(col(ift,IF,2))|set(col(xt,X,1)):
        if not idx.isdecimal():continue
        aliases={idx,string(ift.get(IF+".2."+idx)),string(xt.get(X+".1."+idx))}
        for alias in wanted&aliases:names.setdefault(alias,set()).add(idx)
    selected={next(iter(v)) for v in names.values() if len(v)==1}
    ambiguous={i for v in names.values() if len(v)>1 for i in v}
    rows={}
    # Manual confirmation is optional; automatic candidates must be known LAN
    # terminals, not merely arbitrary MACs learned on a forwarding port.
    eligible=selected|{str(i) for i,m in unique.items() if known_macs is not None and m in known_macs}
    for idx in sorted(eligible-ambiguous,key=int):
        mac=unique.get(int(idx));key=addr+"/"+idx
        if not mac or mac in blocked_macs or key in blocked_ports:continue
        try:
            if number(ift.get(IF+".3."+idx))!=6 or number(ift.get(IF+".8."+idx))!=1:continue
            # ifHighSpeed may be zero. Use non-saturated ifSpeed if available.
            try:speed=number(xt.get(X+".15."+idx))
            except Unavailable:speed=0
            if not speed:
                try:
                    bps=number(ift.get(IF+".5."+idx))
                    speed=bps/1000000 if 0<bps<4294967295 else 0
                except Unavailable:speed=0
            if not 0<=speed<=400000:continue
            rx=number(xt.get(X+".6."+idx),"Counter64")
            tx=number(xt.get(X+".10."+idx),"Counter64")
            disc=number(xt.get(X+".19."+idx));change=number(ift.get(IF+".9."+idx))
            if disc>clock or change>clock:continue
        except Unavailable:continue
        rows[key]=dict(mac=mac,rx=rx,tx=tx,disc=disc,change=change,clock=clock,at=at,speed=speed,scope='confirmed' if idx in selected else 'candidate')
    return rows
def known_lan_macs():
    # The existing local neighbour table is passive, bounded and does not scan.
    try:
        r=subprocess.run(["ip","-j","neigh","show"],capture_output=True,timeout=1)
        if r.returncode or len(r.stdout)>524288:return set()
        data=json.loads(r.stdout)
        if not isinstance(data,list):return set()
        return {str(n.get("lladdr","")).lower() for n in data if isinstance(n,dict)
                and MAC.fullmatch(str(n.get("lladdr","")).lower())
                and set(n.get("state",[]) if isinstance(n.get("state"),list) else [n.get("state")]) & {"REACHABLE","STALE","DELAY","PROBE","PERMANENT"}}
    except (OSError,ValueError,TypeError,subprocess.TimeoutExpired):return set()
def blockers():
    macs=set();ports=set()
    for p in Path("/sys/class/net").glob("*/address"):
        try:macs.add(p.read_text().strip().lower())
        except OSError:pass
    try:graph=json.loads(read_limit("/var/run/tgeek-topology/sample",196608))
    except (OSError,ValueError,Unavailable):return macs,ports
    if not isinstance(graph,dict):return macs,ports
    def port_id(value):
        m=re.fullmatch(r"switch:([0-9.]+):port:([0-9]+)",str(value))
        if m:ports.add(m[1]+"/"+m[2])
    for n in graph.get("nodes",[]):
        if not isinstance(n,dict):continue
        info=n.get("info") or {}
        if not isinstance(info,dict):continue
        infra=n.get("kind") in ("router","switch","wifi","network_device","group","modem")
        if infra or info.get("connection_medium")=="wireless" or info.get("last_attachment_medium")=="wireless" or info.get("ap_association") or info.get("medium_conflict") or info.get("ap_parent_conflict") or info.get("pve_vm") or info.get("pve_ambiguous"):
            for k in ("mac","management_mac","ap_management_mac","chassis_id"):
                m=str(info.get(k,"")).lower()
                if MAC.fullmatch(m):macs.add(m)
        if infra:
            port_id(n.get("parent"));port_id(info.get("ap_uplink_port"));port_id(info.get("last_ap_uplink_port"))
        if n.get("kind")=="wifi" or info.get("connection_medium")=="wireless" or info.get("ap_association"):
            port_id(info.get("switch_port"));port_id(info.get("ap_uplink_candidate_port"))
        if n.get("kind")=="switch":
            for key in ("uplink_port",):
                idx=str(info.get(key,""))
                if idx.isdecimal():port_id(str(n.get("id"))+":port:"+idx)
                else:port_id(idx)
    return macs,ports
def walk_once(tool,addr,ver,env,root):
    args=[tool,"-v",ver,"-t","0.8","-r","0","-On","-Oe","-Ot","-m",""]
    if tool.endswith("snmpbulkwalk"):args+=["-Cr12"]
    args+=["udp:"+addr+":161",root]
    try:
        with tempfile.TemporaryFile(dir=DIR) as f:
            result=subprocess.run(args,env=env,stdout=f,stderr=subprocess.DEVNULL,timeout=2.5 if tool.endswith('snmpbulkwalk') else 5.0)
            if result.returncode:raise Unavailable('SNMP exit '+str(result.returncode))
            f.seek(0);data=f.read(CAP+1)
        if len(data)>CAP:raise Unavailable()
        return parse_walk(data,root)
    except subprocess.TimeoutExpired:raise Unavailable('SNMP timeout')
    except (OSError,UnicodeError):raise Unavailable('SNMP tool or encoding error')
def walk(tool,addr,ver,env,root):
    try:return walk_once(tool,addr,ver,env,root)
    except Unavailable as first:
        fallback=shutil.which("snmpwalk") if tool.endswith("snmpbulkwalk") else None
        if not fallback:raise
        # Retry with GETNEXT, never accept a truncated bulk response.
        try:return walk_once(fallback,addr,ver,env,root)
        except Unavailable as second:raise Unavailable("bulk: "+str(first)+"; walk: "+str(second))
def collect(target,tool,blocked_macs,blocked_ports,known_macs=None,diagnostics=None):
    addr,ver,wanted,auth=target
    stage='init'
    try:
        with tempfile.TemporaryDirectory(prefix=".switch-auth-",dir=DIR) as d:
            f=Path(d)/"snmp.conf";f.write_text(auth);f.chmod(0o600)
            env=dict(os.environ,LC_ALL="C",SNMPCONFPATH=d,SNMP_PERSISTENT_DIR=d,MIBS="")
            stage='uptime'
            before=number(walk(tool,addr,ver,env,UP).get(UP+".0"))
            started=time.monotonic()
            def read_column(base,colnum):
                nonlocal stage
                stage=('if' if base==IF else 'ifx')+'-column-'+str(colnum)
                if time.monotonic()-started>28:raise Unavailable('column collection deadline')
                return walk(tool,addr,ver,env,base+'.'+str(colnum))
            ift={};xt={}
            for n in (2,3,8,9):
                ift.update(read_column(IF,n))
            for n in (1,15,19):
                xt.update(read_column(X,n))
            if any(number(v)==0 for v in col(xt,X,15).values()) or not col(xt,X,15):
                try:ift.update(read_column(IF,5))
                except Unavailable:pass
            stage='bridge-map'
            bridge=walk(tool,addr,ver,env,MAP)
            stage='fdb'
            fdb=walk(tool,addr,ver,env,FDB)
            stage='qfdb'
            qfdb=walk(tool,addr,ver,env,QFDB)
            # Adjacent counter columns, timestamp their midpoint.
            a=uptime()
            xt.update(read_column(X,6));xt.update(read_column(X,10))
            at=(a+uptime())/2
            stage='uptime-end'
            after=number(walk(tool,addr,ver,env,UP).get(UP+".0"))
            stage='validation'
            if after<before or after-before>3500:raise Unavailable('unstable sample window')
            rows=candidates(addr,wanted,ift,xt,bridge,fdb,qfdb,after,at,blocked_macs,blocked_ports,known_macs)
            if diagnostics is not None:diagnostics[addr]={'stage':'complete','eligible_ports':len(rows),'manual_ports':len(wanted),'known_lan_macs':len(known_macs or set()),'bridge_mappings':len(bridge),'fdb_entries':len(col(fdb,FDB,2)),'qfdb_entries':len(col(qfdb,QFDB,2)),'if_counter64_rx':len(col(xt,X,6)),'if_counter64_tx':len(col(xt,X,10)),'unknown_link_speed_ports':sum(r['speed']==0 for r in rows.values()),'reason':'ok' if rows else 'no eligible exclusive mapped port with Counter64'}
            return rows
    except (Unavailable,OSError,ValueError,TypeError) as e:
        if diagnostics is not None:diagnostics[addr]={'stage':stage,'reason':str(e) if isinstance(e,Unavailable) and str(e) else 'missing, malformed or incomplete MIB data'}
        return {}
def unique_rows(rows):
    counts={}
    for row in rows.values():counts[row["mac"]]=counts.get(row["mac"],0)+1
    return {k:v for k,v in rows.items() if counts[v["mac"]]==1}
def rate(old,new):
    try:
        dt=new["at"]-old["at"];clock_dt=(new["clock"]-old["clock"])/100
        if not 3<=dt<=40 or clock_dt<=0 or abs(clock_dt-dt)>5:return None
        if any(old[k]!=new[k] for k in ("mac","disc","change","speed","scope")):return None
        dr=new["rx"]-old["rx"];ds=new["tx"]-old["tx"]
        if min(dr,ds)<0:return None
        # Unknown speed is not negotiated speed; retain a global anomaly ceiling.
        ceiling=new["speed"] or 400000
        if max(dr,ds)/dt>ceiling*125000*1.25:return None
        # Switch egress goes to client (download); ingress comes from client (upload).
        return ds/dt,dr/dt,dt
    except (KeyError,TypeError,ValueError):return None
def active():
    try:
        age=time.time()-int(read_limit(DIR/"switch-reader-at",32))
        return 0<=age<=6
    except (OSError,ValueError,Unavailable):return False
def main():
    os.umask(0o077)
    if not active():return
    tool=shutil.which("snmpbulkwalk") or shutil.which("snmpwalk")
    if not tool:
        atomic(DIR/'switch-diagnostics.json',json.dumps(dict(stage='tool',reason='snmpwalk/snmpbulkwalk not installed')))
        return
    # Yield to the existing optional topology SNMP collector, never wait on it.
    if Path("/var/run/tgeek-topology/lock").exists():
        return
    lock=os.open(DIR/"switch-rate.lock",os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
    try:
        try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:return
        if not active():return
        raw=read_limit(CONFIG,16384);signature=hashlib.sha256(raw).hexdigest()
        targets=normalize(raw)
        prior={}
        try:
            previous=json.loads(read_limit(DIR/"switch-state.json",65536))
            if previous.get("config")==signature:prior=previous.get("rows",{})
        except (OSError,ValueError,Unavailable,AttributeError):pass
        rows={};diagnostics={}
        if targets:
            bm,bp=blockers();known=known_lan_macs()
            with concurrent.futures.ThreadPoolExecutor(max_workers=min(4,len(targets))) as pool:
                for result in pool.map(lambda target:collect(target,tool,bm,bp,known,diagnostics),targets):rows.update(result)
        rows=unique_rows(rows)
        # Recheck current topology after the SNMP walks (AP may have reappeared).
        bm,bp=blockers()
        rows={k:v for k,v in rows.items() if k not in bp and v["mac"] not in bm}
        # Config changed while collecting: discard rather than publish mismatched data.
        if hashlib.sha256(read_limit(CONFIG,16384)).hexdigest()!=signature:return
        lines=[]
        for key,row in rows.items():
            value=rate(prior.get(key,{}),row)
            if value:
                down,up,dt=value
                lines.append("TGEEK_SWITCH_RATE\t%s\t%.2f\t%.2f\t%.2f\t%.2f\t%s\t%s"%(row["mac"],down,up,row["at"],dt,key,row["scope"]))
        atomic(DIR/"switch-state.json",json.dumps(dict(config=signature,rows=rows),separators=(",",":")))
        atomic(DIR/"switch-diagnostics.json",json.dumps(dict(sampled_at=int(time.time()),targets=len(targets),eligible=len(rows),published_rates=len(lines),known_lan_macs=len(known) if targets else 0,reason='no enabled SNMP target (Web-only targets cannot supply counters)' if not targets else 'waiting for two consistent samples' if rows and not lines else 'see per-switch stages',switches=diagnostics),ensure_ascii=False))
        atomic(DIR/"switch.snapshot","\n".join(lines)+("\n" if lines else ""))
    finally:os.close(lock)
if __name__=="__main__":
    try:main()
    except (OSError,ValueError,TypeError,Unavailable):pass
