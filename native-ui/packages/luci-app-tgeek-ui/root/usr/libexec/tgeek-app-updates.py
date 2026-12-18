"""Compute single-application upgrades from installed packages and trusted sources."""
import re, subprocess, sys, json, time, hashlib
from pathlib import Path
BASE=Path('/tmp/tgeek-apps')
CACHE=BASE/'updates.json'
ROOT=Path('/usr/share/tgeek-ui')
def run(*args):
 return subprocess.check_output(args,text=True,timeout=120)
def valid(v):
 return bool(re.fullmatch(r'[0-9][a-zA-Z0-9._+~:-]{0,100}',v))
def newer(pm,v,old):
 if not valid(v) or not valid(old) or v==old:return False
 if pm=='apk':return run('apk','version','-t',v,old).strip()=='>'
 return subprocess.call(['opkg','compare-versions',v,'>',old])==0
def readfeed(pm):
 result={}
 if pm=='apk':
  for line in run('apk','list','--all','--manifest').splitlines():
   p=line.split()
   if len(p)>=2 and valid(p[1]):result.setdefault(p[0],[]).append(p[1])
 else:
  for line in run('opkg','list-upgradable').splitlines():
   p=line.split(' - ')
   if len(p)==3 and valid(p[2]):result[p[0]]=[p[2]]
 return result
def rows(path):
 return [s.split('|') for s in path.read_text().splitlines() if s]
def plans(pm,release,arch,target,kernel,feed,installed):
 result={}
 for key,mode,names,lang,req,label in rows(ROOT/'catalog.tsv'):
  pkgs=names.split()
  if key=='wan-guard':pkgs=[pkgs[-1 if pm=='apk' else 0]]
  if not all(p in installed for p in pkgs):continue
  if lang in installed:pkgs.append(lang)
  if key in ('nikki','mosdns-base') and 'luci-i18n-'+key.split('-')[0]+'-zh-cn' in installed:pkgs.append('luci-i18n-'+key.split('-')[0]+'-zh-cn')
  changes={};asset=None
  if mode=='official' or key in ('nikki','mosdns-base','oaf'):
   if feed is None:continue
   for p in pkgs:
    if p.startswith('kmod-'):continue
    best=installed[p]
    for v in feed.get(p,[]):
     if newer(pm,v,best):best=v
    if best!=installed[p]:changes[p]=best
   if key=='oaf' and changes:continue
  elif mode=='package' and len(pkgs)==1:
   p=pkgs[0]
   for row in rows(ROOT/'assets.tsv'):
    if row[0]!=key or row[6]!='package' or not all(a in ('*',b) for a,b in zip(row[1:6],['.'.join(release.split('.')[:2]),release,arch,target,kernel])):continue
    pattern=r'-(.+?)(?:-unsigned)?\.apk' if pm=='apk' else r'_(.+)_all\.ipk'
    m=re.fullmatch(re.escape(p)+pattern,row[7])
    if m and newer(pm,m[1],installed[p]):changes[p]=m[1];asset=row
  if changes:
   item=dict(current={p:installed[p] for p in pkgs},changes=changes,asset=asset)
   item['token']=hashlib.sha256(json.dumps(item,sort_keys=True).encode()).hexdigest()
   result[key]=item
 return result
def main():
 op,pm,release,arch,target,kernel,source,*args=sys.argv[1:]
 installed=dict(x.split()[:2] for x in sys.stdin if len(x.split())>=2)
 if op=='check':
  feed=readfeed(pm) if source=='ok' else None
  data=plans(pm,release,arch,target,kernel,feed,installed)
  tmp=CACHE.with_suffix('.new')
  tmp.write_text(json.dumps([time.time(),data]))
  tmp.replace(CACHE)
  print('可更新应用数量',len(data),'。第三方包按内置校验清单检查，订阅包按已配置软件源检查。OAF 内核组件和脚本需手动维护。')
  if feed is None:sys.exit('软件源刷新失败，仅完成内置固定版本检查')
  return
 if not CACHE.exists():
  if op=='verify':sys.exit('更新记录缺失')
  return
 stamp,data=json.loads(CACHE.read_text())
 if op=='verify':
  key,token=args
  if key not in data or token!=data[key]['token'] or any(installed.get(p)!=v for p,v in data[key]['changes'].items()):sys.exit('安装后版本与预期不一致，请刷新检查')
  return
 if not 0<=time.time()-stamp<1800:return
 for key,item in data.items():
  if any(installed.get(p)!=v for p,v in item['current'].items()):continue
  if op=='show':
   print('update',key,item['token'],', '.join(p+' '+installed[p]+' → '+v for p,v in item['changes'].items()),sep='|')
  elif args==[key,item['token']]:
   feed=None if item['asset'] else readfeed(pm)
   if plans(pm,release,arch,target,kernel,feed,installed).get(key)!=item:sys.exit('版本已变化，请重新检查')
   if item['asset']:print('|'.join(item['asset']))
   else:
    for p,v in item['changes'].items():print(p+'='+v)
   return
if __name__=='__main__':main()
