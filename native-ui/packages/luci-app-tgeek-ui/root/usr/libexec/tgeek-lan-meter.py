#!/usr/bin/python3
"""Bounded LAN traffic accounting. Counters live in an isolated netdev table."""
import datetime as dt
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

TABLE = 'netdev tgeek_lan_bytes'
ROOT = Path('/var/run/tgeek-lan-bytes')
OUT = ROOT / 'snapshot'
STATE = ROOT / 'status'
HEART = Path('/tmp/tgeek-panel/traffic/reader-at')
LIMIT = 512

def period(now, cycle, day):
    date = now.date()
    if cycle == 'boot':
        return 'boot'
    if cycle == 'week':
        date -= dt.timedelta(days=date.weekday())
    elif cycle == 'month':
        if date.day < day:
            date = date.replace(day=1) - dt.timedelta(days=1)
        date = date.replace(day=day)
    elif cycle != 'day':
        raise ValueError('invalid cycle')
    return date.isoformat()

def run(*cmd, data=None):
    return subprocess.run(cmd, input=data, text=True, stdout=subprocess.PIPE,
                          timeout=5, check=True).stdout

def rules(dev, replace=False):
    if not re.fullmatch(r'[a-zA-Z0-9_.-]{1,15}', dev) or dev in ('lo', '.', '..'):
        raise ValueError('invalid LAN interface')
    lines = ['delete table '+TABLE] if replace else []
    lines.append('add table '+TABLE)
    for name,hook,field in [('up','ingress','saddr'),('down','egress','daddr')]:
        lines += [
            f'add set {TABLE} {name} {{ type ether_addr; flags dynamic; size {LIMIT}; }}',
            f'add chain {TABLE} {name}_hook {{ type filter hook {hook} device "{dev}" priority 0; policy accept; }}',
            f'add rule {TABLE} {name}_hook ether type {{ ip, ip6 }} ether daddr & 01:00:00:00:00:00 == 00:00:00:00:00:00 update @{name} {{ ether {field} counter }}']
    return '\n'.join(lines)+'\n'

def parse(raw):
    records = {}
    full = False
    for index,name in enumerate(('down','up')):
        block = re.search(r'\bset '+name+r'\s*\{([^}]*\}?)', raw)
        if not block or name+'_hook' not in raw or 'update @'+name not in raw:
            raise ValueError('missing hook or counter set')
        entries = re.findall(r'([0-9a-fA-F:]{17})\s+counter packets \d+ bytes (\d+)',block[1])
        if 'elements =' in block[1] and not entries:
            raise ValueError('unsupported nft output')
        full |= len(entries) >= LIMIT
        for mac,value in entries:
            mac = mac.lower()
            if mac == '00:00:00:00:00:00':
                continue
            records.setdefault(mac,[0,0])[index] = int(value)
    return records, full or len(records)>LIMIT

def write(path,text):
    tmp = path.with_suffix('.new')
    tmp.write_text(text)
    tmp.replace(path)

def render(records, epoch, stamp, previous, elapsed):
    lines = [f'TGEEK_DEVICE_SAMPLE\tnft-{epoch}\t{stamp:.2f}',
             f'TGEEK_DEVICE_STATUS\tcomplete\t{len(records)}']
    for mac,(rx,tx) in records.items():
        lines.append(f'TGEEK_DEVICE_BYTES\t{mac}\t{rx}\t{tx}')
        if mac in previous and 0 < elapsed <= 12:
            a,b = previous[mac]
            if rx>=a and tx>=b:
                lines.append(f'TGEEK_DEVICE_RATE\t{mac}\t{(rx-a)/elapsed:.2f}\t{(tx-b)/elapsed:.2f}\t{stamp:.2f}')
    return '\n'.join(lines)+'\n'

def exists():
    return any(line.strip()=='table '+TABLE for line in run('nft','list','tables').splitlines())

def main(dev,cycle,day):
    os.umask(0o077)
    ROOT.mkdir(mode=0o700,exist_ok=True)
    day = int(day)
    if not 1 <= day <= 28:
        raise ValueError('day must be 1..28')
    period(dt.datetime.now(),cycle,day)
    try:
        state = json.loads(STATE.read_text())
    except (OSError,ValueError):
        state = {}
    previous, last, due = {}, 0, 0
    while True:
        now = dt.datetime.now()
        key = period(now,cycle,day)
        stamp = time.clock_gettime(time.CLOCK_BOOTTIME)
        try:
            active = 0 <= time.time()-HEART.stat().st_mtime < 7
        except OSError:
            active = False
        rollover = state.get('period','') < key
        if rollover or stamp>=due or (active and stamp-last>=1.8):
            try:
                idx = (Path('/sys/class/net')/dev/'ifindex').read_text().strip()
                signature = [dev,idx,cycle,day]
                rebuild = state.get('config')!=signature or rollover
                if not rebuild:
                    try:
                        raw = run('nft','-n','list','table',*TABLE.split())
                        records,full = parse(raw)
                    except subprocess.CalledProcessError:
                        if exists():
                            raise
                        rebuild = True
                if rebuild:
                    run('nft','-f','-',data=rules(dev,exists()))
                    state = dict(config=signature,period=key,start=int(time.time()))
                    previous, records, full = {}, {}, False
                if full and not state.get('full'):
                    print('LAN meter capacity reached; new devices may be missing',file=sys.stderr)
                state['full'] = full
                # Keep existing devices when a one-sided flood fills the sets.
                if len(records)>LIMIT:
                    keep = list(dict.fromkeys([*previous,*records]))[:LIMIT]
                    records = {m:records[m] for m in keep if m in records}
                write(STATE,json.dumps(state))
                write(OUT,render(records,state['start'],stamp,previous,stamp-last))
                previous,last,due = records,stamp,stamp+60
            except (OSError,subprocess.SubprocessError,ValueError) as exc:
                OUT.unlink(missing_ok=True)
                print('LAN meter unavailable, retaining legacy sampling:',exc,file=sys.stderr)
                time.sleep(30)
                continue
        time.sleep(min(2, max(0.05,60-now.second-now.microsecond/1e6)))

if __name__=='__main__':
    main(*sys.argv[1:])
