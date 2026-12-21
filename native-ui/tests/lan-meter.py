import runpy,datetime as dt,sys
from pathlib import Path
meter=runpy.run_path(str(Path(__file__).resolve().parents[1]/'packages/luci-app-tgeek-ui/root/usr/libexec/tgeek-lan-meter.py'))
p=meter['period']
a=dt.datetime(2026,12,31,23,59,59)
b=a+dt.timedelta(seconds=1)
assert p(a,'month',1)=='2026-12-01' and p(b,'month',1)=='2027-01-01'
assert p(a,'month',20)==p(b,'month',20)=='2026-12-20'
assert p(a,'boot',1)==p(b,'boot',1)
assert p(a,'week',1)==p(b,'week',1)=='2026-12-28'
assert p(a,'day',1)!=p(b,'day',1)
if sys.argv[1]=='rules':
    print(meter['rules']('br-lan'))
else:
    rows,full=meter['parse'](sys.stdin.read())
    print(rows)
    rx,tx=rows['02:00:00:00:00:01']
    assert not full and rx>0 and tx>0
    if sys.argv[1]=='dual':
        old=list(map(int,Path('v4').read_text().split()))
        assert rx>old[0] and tx>old[1]
    else:
        Path('v4').write_text(f'{rx} {tx}')
    if sys.argv[1]=='dual':
        snapshot = meter['render'](rows,1700000000,full)
        assert snapshot.startswith('TGEEK_LAN_METER\t1700000000\t1\t0\n')
        assert f'TGEEK_LAN_BYTES\t02:00:00:00:00:01\t{rx}\t{tx}' in snapshot
        Path('snapshot').write_text(snapshot)
        print(meter['rules']('br-lan',True),file=open('rollover.nft','w'))
