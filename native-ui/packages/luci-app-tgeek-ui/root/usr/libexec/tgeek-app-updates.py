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
def same_installed_version(key,actual,expected):
 if actual==expected:return True
 # Login Release filenames carry the upstream version, while SDK packages
 # append the native package revision (e.g. 1.3.1-r1 or 1.3.1-1).
 return key=='login' and isinstance(actual,str) and isinstance(expected,str) and bool(re.fullmatch(re.escape(expected)+r'-(?:r)?\d+',actual))
def readfeed(pm):
 result={}
 if pm=='apk':
  # --manifest lists installed packages; query the repository, not the installed DB.
  wanted=set()
  for key,mode,pkgs,lang,req,label in rows(ROOT/'catalog.tsv'):
   if mode=='official' or key in ('nikki','mosdns-base','oaf'):
    wanted.update(p for p in pkgs.split() if p!='-' and not p.startswith('kmod-'))
    if lang!='-':wanted.add(lang)
    if key in ('nikki','mosdns-base'):wanted.add('luci-i18n-'+key.split('-')[0]+'-zh-cn')
  if not wanted:return result
  raw=run('apk','query','--from','repositories','--all-matches','--format','json','--fields','name,version',*sorted(wanted))
  entries=json.loads(raw)
  if not isinstance(entries,list):raise ValueError('软件源查询结果格式无效')
  for item in entries:
   if not isinstance(item,dict):continue
   name,v=item.get('name'),item.get('version')
   if isinstance(name,str) and name in wanted and isinstance(v,str) and valid(v):
    result.setdefault(name,[]).append(v)
 else:
  for line in run('opkg','list').splitlines():
   p=line.split(' - ')
   if len(p)>=2 and valid(p[1]):result.setdefault(p[0],[]).append(p[1])
 return result
def rows(path):
 return [s.split('|') for s in path.read_text().splitlines() if s]
RULES='mosdns-rules'
PACKAGE='luci-app-tgeek-mosdns-rules'
REPO='yuanyunxing-crypto/tgeek-mosdns-rules'

RELEASES={
 'login':('yuanyunxing-crypto/luci-app-tgeek-login','luci-app-tgeek-login'),
 'ddns':('yuanyunxing-crypto/tgeek-ddns-openwrt','luci-app-tgeekddns'),
 'wan-guard':('yuanyunxing-crypto/TGEEK-WAN-Guard','luci-app-tgeek-wan-guard'),
 'device-routing':('yuanyunxing-crypto/tgeek-nikki-device-routing','luci-app-tgeek-nikki'),
}
# The source project has not published a Release yet. Its 0.1.8 files are
# pinned to an immutable commit and must never be reported as the latest.
# APK installation additionally verifies the package with the bundled key.
def routing_pinned(pm,release,arch,target):
 if arch!='x86_64' or target!='x86_64' or not re.fullmatch(r'(24\.10|25\.12)\.\d+',release):
  raise ValueError('设备分流固定包尚未验证当前系统或架构')
 if pm=='apk' and release.startswith('25.12.'):
  name='luci-app-tgeek-nikki-0.1.8-r1.apk'; ver='0.1.8-r1'
  sha='7e5e1f431df8d1b35fa81268abaaa931cc76aaa1b67c01780d4ba4c7d33efb39'
 elif pm=='opkg' and release.startswith('24.10.'):
  name='luci-app-tgeek-nikki_0.1.8-1_all.ipk'; ver='0.1.8-1'
  sha='343a068e62ce1ffeac221847bfac16fb0676642696551804ee9a63d304a813a0'
 else:raise ValueError('包管理器与 OpenWrt 版本不匹配')
 url=('https://github.com/yuanyunxing-crypto/tgeek-nikki-device-routing/raw/'
      'b18ec0c34d26ced40a975b3217cf205bea5c9e9d/release/'+name)
 return ver,['device-routing',release.rsplit('.',1)[0],release,arch,target,'*','package',name,url,sha]

def github_releases(repo):
 releases=json.loads(download('https://api.github.com/repos/'+repo+'/releases?per_page=100'))
 if not isinstance(releases,list):raise ValueError('GitHub Release 列表格式无效')
 return sorted((r for r in releases if isinstance(r,dict) and r.get('draft') is False),key=lambda r:r.get('published_at') or r.get('created_at') or '',reverse=True)
def github_asset(key,pm,release,arch,target):
 repo,pkg=RELEASES[key]
 if key=='wan-guard' and pm=='opkg':pkg='tgeek-wan-guard'
 if pm!=('apk' if release.startswith('25.') else 'opkg'):
  raise ValueError('包管理器与 OpenWrt 版本不匹配')
 try: releases=github_releases(repo)
 except (ValueError,OSError,subprocess.SubprocessError):
  if key=='device-routing':return routing_pinned(pm,release,arch,target)
  raise
 for meta in releases:
  tag=meta.get('tag_name','')
  if not tag or meta.get('draft') is not False:continue
  candidates=[]
  for a in meta.get('assets',[]):
   name=a.get('name','')
   if name.endswith('-unsigned.apk'):continue
   ver=None
   exact=False
   if key=='login':
    # Login publishes SDK build baselines; its project supports the whole
    # matching OpenWrt stable series on the same architecture.
    ext=r'\.apk' if pm=='apk' else r'\.ipk'
    match=re.fullmatch(re.escape(pkg)+r'_(.+)_openwrt-(\d+\.\d+\.\d+)_'+re.escape(arch)+ext,name)
    if match and re.fullmatch(r'(24\.10|25\.12)\.\d+',release) and match[2].rsplit('.',1)[0]==release.rsplit('.',1)[0]:
     ver=match[1];exact=match[2]==release
   elif pm=='apk':
    prefix=pkg+'-';suffix='.apk'
    if name.startswith(prefix) and name.endswith(suffix):ver=name[len(prefix):-len(suffix)]
   else:
    prefix=pkg+'_';suffix='_all.ipk'
    if name.startswith(prefix) and name.endswith(suffix):ver=name[len(prefix):-len(suffix)]
   digest=a.get('digest') or ''
   if ver and valid(ver) and re.fullmatch(r'sha256:[0-9a-f]{64}',digest):
    candidates.append((name,ver,digest[7:],exact))
  if key=='login' and any(c[3] for c in candidates):
   candidates=[c for c in candidates if c[3]]
  if len(candidates)==1:
   name,ver,sha,_=candidates[0]
   base='https://github.com/'+repo+'/releases/download/'+tag+'/'
   return ver,[key,release.split('.')[0]+'.'+release.split('.')[1],release,arch,target,'*','package',name,base+name,sha]
 if key=='device-routing':return routing_pinned(pm,release,arch,target)
 raise ValueError('没有找到匹配当前系统的正式版或开发预览版安装包（需要唯一资产及 SHA256）')

def download(url):
 try:return fetch(url)
 except (OSError,subprocess.SubprocessError):
  if not proxy or not url.startswith('https://github.com/'):raise
  return fetch('https://gh-proxy.com/'+url)
proxy=False
def fetch(url):
 return run('curl','-q','-fsSL','--proto','=https','--proto-redir','=https','--connect-timeout','8','--max-time','25','--max-filesize','1048576',url)
def rules_asset(pm,release,arch,target):
 if arch!='x86_64' or target!='x86_64' or not re.fullmatch(r'(24\.10|25\.12)\.\d+',release) or pm!=('apk' if release.startswith('25.') else 'opkg'):
  raise ValueError('当前系统或架构不支持该安装包')
 for meta in github_releases(REPO):
  tag=meta.get('tag_name','')
  if not re.fullmatch(r'v\d+\.\d+\.\d+(?:[-+][0-9A-Za-z.-]+)?',tag):continue
  base='https://github.com/'+REPO+'/releases/download/'+tag+'/'
  assets={a['name']:a for a in meta.get('assets',[]) if isinstance(a,dict) and 'name' in a}
  pattern=re.escape(PACKAGE)+('-' if pm=='apk' else '_')+'('+re.escape(tag[1:])+r'-r\d+)'+(r'\.apk' if pm=='apk' else r'_all\.ipk')
  matches=[re.fullmatch(pattern,n) for n in assets if re.fullmatch(pattern,n)]
  if len(matches)!=1 or 'SHA256SUMS' not in assets:continue
  name,ver=matches[0][0],matches[0][1]
  if proxy and not assets[name].get('digest'):raise ValueError('代理模式需要 GitHub API 提供包摘要，请使用直连')
  sums=[p[0] for p in map(str.split,download(base+'SHA256SUMS').splitlines()) if len(p)==2 and p[1] in (name,'*'+name)]
  if len(sums)!=1 or not re.fullmatch('[0-9a-f]{64}',sums[0]) or assets[name].get('digest') not in (None,'sha256:'+sums[0]):
   raise ValueError('发布包摘要不一致')
  return ver,[RULES,release.rsplit('.',1)[0],release,arch,target,'*','package',name,base+name,sums[0]]
 raise ValueError('没有找到匹配的正式版或开发预览版 MosDNS Rules 安装包')

OAF_REPO='yuanyunxing-crypto/tgeek-openwrt-ui'
def oaf_assets(pm,release,arch,target,kernel,installed):
 if pm!='apk' or arch!='x86_64' or target!='x86_64' or not re.fullmatch(r'25[.]12[.]\d+',release):
  raise ValueError('当前系统需要使用对应架构和包管理器的 OAF 安装包')
 current=installed.get('kernel','')
 match=re.fullmatch(r'([0-9]+[.][0-9]+[.][0-9]+)~([0-9a-f]{32})-r([0-9]+)',current)
 if not match or match[1]!=kernel:
  raise ValueError('运行内核与已安装 kernel ABI 不一致或无法读取')
 abi=match[2]
 tagpattern=(r'oaf-v[0-9]+[.][0-9]+[.][0-9]+-ow'+re.escape(release)+'-'+
             re.escape(target)+'-k'+re.escape(kernel)+'-a'+abi+
             ('' if match[3]=='1' else '-kr'+match[3]))
 def selected(rows):
  if len(rows)!=5:return False
  names=[r[7] for r in rows]
  return (len(set(names))==5 and sum(r[6]=='key' for r in rows)==1 and
          sum(bool(re.fullmatch(r'kmod-oaf-'+re.escape(kernel)+r'-r[0-9]+[.]apk',n)) for n in names)==1 and
          sum(bool(re.fullmatch(r'appfilter-[0-9A-Za-z._+-]+[.]apk',n)) for n in names)==1 and
          sum(bool(re.fullmatch(r'luci-app-oaf-[0-9A-Za-z._+-]+[.]apk',n)) for n in names)==1 and
          names.count('luci-i18n-oaf-zh-cn.apk')==1 and
          names.count('tgeek-oaf-'+release+'.pem')==1 and
          all(r[6]==('key' if r[7].endswith('.pem') else 'package') and re.fullmatch(r'[0-9a-f]{64}',r[9]) for r in rows))
 try: releases=github_releases(OAF_REPO)
 except (ValueError,OSError,subprocess.SubprocessError):releases=[]
 for meta in releases:
  tag=meta.get('tag_name','')
  if not re.fullmatch(tagpattern,tag):continue
  base='https://github.com/'+OAF_REPO+'/releases/download/'+tag+'/'
  rows0=[]
  for a in meta.get('assets',[]):
   name=a.get('name',''); digest=a.get('digest') or ''
   if not re.fullmatch(r'sha256:[0-9a-f]{64}',digest):continue
   if not (re.fullmatch(r'(?:kmod-oaf|appfilter|luci-app-oaf)-[0-9A-Za-z._+-]+[.]apk',name)
           or name=='luci-i18n-oaf-zh-cn.apk' or name=='tgeek-oaf-'+release+'.pem'):continue
   kind='key' if name.endswith('.pem') else 'package'
   rows0.append(['oaf','25.12',release,arch,target,kernel,kind,name,base+name,digest[7:]])
  if selected(rows0):return rows0
 # For network/API failure, use only packages pinned in the installed UI
 # whose release tag embeds this exact kernel ABI.
 fallback=[row for row in rows(ROOT/'assets.tsv') if len(row)==10 and row[0]=='oaf'
           and row[6] in ('package','key') and all(a in ('*',b) for a,b in
           zip(row[1:6],['25.12',release,arch,target,kernel]))
           and re.fullmatch(tagpattern,row[8].split('/releases/download/')[-1].split('/')[0])]
 tags={row[8].split('/releases/download/')[-1].split('/')[0] for row in fallback}
 if len(tags)==1 and selected(fallback):return fallback
 raise ValueError('暂无匹配 '+release+' / '+target+' / 内核 ABI '+current+' 的 OAF 包')


firewall_pinned_used=False
def firewall_asset(pm,release,arch,target,kernel):
 global firewall_pinned_used
 firewall_pinned_used=False
 if pm!=('apk' if release.startswith('25.') else 'opkg'):raise ValueError('包管理器不匹配')
 if release.startswith('24.10.'):
  prefix='TGEEK-Firewall-Fix-V'; kind='stage'
 elif release=='25.12.6' and arch=='x86_64' and target=='x86_64' and kernel=='6.12.112':
  prefix='TGEEK-Docker-Firewall-Fix-V'; kind='script'
 elif release=='25.12.7' and arch=='x86_64' and target=='x86_64' and kernel=='6.12.122':
  # Package can be downloaded for inspection, not automatically applied to
  # a version for which the upstream project does not yet claim validation.
  prefix='TGEEK-Docker-Firewall-Fix-V'; kind='stage'
 else:raise ValueError('当前系统没有经过验证的 Firewall Fix 资产')
 repo='yuanyunxing-crypto/TGEEK-Firewall-Fix'
 try: releases=github_releases(repo)
 except (ValueError,OSError,subprocess.SubprocessError):releases=[]
 for meta in releases:
  for a in meta.get('assets',[]):
   name=a.get('name','')
   if not name.startswith(prefix) or not name.endswith('.tar.gz'):continue
   digest=a.get('digest') or ''
   if not re.fullmatch(r'sha256:[0-9a-f]{64}',digest):continue
   ver=name[len(prefix):-len('.tar.gz')]
   if not valid(ver):continue
   tag=meta.get('tag_name','')
   url='https://github.com/'+repo+'/releases/download/'+tag+'/'+name
   return [ 'firewall-fix',release.split('.')[0]+'.'+release.split('.')[1],release,arch,target,kernel,kind,name,url,digest[7:] ]
 # If GitHub's unauthenticated API is temporarily unavailable or rate
 # limited, use only the exact system-matched, digest-pinned catalog entry.
 matches=[r for r in rows(ROOT/'assets.tsv') if len(r)==10 and r[0]=='firewall-fix'
          and r[6]==kind and all(a in ('*',b) for a,b in zip(r[1:6],
          [release.rsplit('.',1)[0],release,arch,target,kernel]))]
 if len(matches)==1:
  firewall_pinned_used=True
  return matches[0]
 raise ValueError('GitHub Release 和固定清单中没有匹配的 Firewall Fix 脚本及 SHA256')

def plans(pm,release,arch,target,kernel,feed,installed,only=None,reports=None):
 result={}
 for key,mode,names,lang,req,label in rows(ROOT/'catalog.tsv'):
  if only and key!=only:continue
  pkgs=names.split()
  if key=='wan-guard':pkgs=['luci-app-tgeek-wan-guard' if pm=='apk' else 'tgeek-wan-guard']
  complete=all(p in installed for p in pkgs)
  if reports is not None:reports[key]='需手动维护'
  if not complete and reports is None:continue
  if lang in installed:pkgs.append(lang)
  if key in ('nikki','mosdns-base') and 'luci-i18n-'+key.split('-')[0]+'-zh-cn' in installed:pkgs.append('luci-i18n-'+key.split('-')[0]+'-zh-cn')
  changes={};asset=None;latest={}
  try:
   if key==RULES:
    v,asset=rules_asset(pm,release,arch,target)
    latest[PACKAGE]=v
   elif key=='firewall-fix':
    row=firewall_asset(pm,release,arch,target,kernel)
    reports[key]=('仓库固定版本 ' if firewall_pinned_used else '最新版本 ')+row[7]+' · '+('下载时校验，维护窗口内确认执行' if row[6]=='script' else '下载时校验，仅暂存不自动执行')
    continue
   elif key=='oaf' and pm=='apk' and arch=='x86_64' and target=='x86_64':
    assetrows=oaf_assets(pm,release,arch,target,kernel,installed)
    if reports is not None:reports[key]='仓库安装包 · 已匹配内核 ABI '+installed['kernel']+' · 安装时验证签名'
    continue
   elif key in RELEASES:
    v,asset=github_asset(key,pm,release,arch,target)
    latest[pkgs[0]]=v
   elif mode=='official' or key in ('nikki','mosdns-base','oaf'):
    if feed is None:raise ValueError('软件源读取失败，请查看任务日志')
    for p in pkgs:
     if p.startswith('kmod-'):continue
     for v in feed.get(p,[]):
      if p not in latest or newer(pm,v,latest[p]):latest[p]=v
   elif mode=='package' and len(pkgs)==1:
    p=pkgs[0]
    for row in rows(ROOT/'assets.tsv'):
     if row[0]!=key or row[6]!='package' or not all(a in ('*',b) for a,b in zip(row[1:6],['.'.join(release.split('.')[:2]),release,arch,target,kernel])):continue
     pattern=r'-(.+?)(?:-unsigned)?[.]apk' if pm=='apk' else r'_(.+)_all[.]ipk'
     m=re.fullmatch(re.escape(p)+pattern,row[7])
     if m and valid(m[1]) and (p not in latest or newer(pm,m[1],latest[p])):latest[p]=m[1];asset=row
   else:continue
   if not latest and not complete and key in ('nikki','mosdns-base') and reports is not None:
    bundles=[r for r in rows(ROOT/'assets.tsv') if len(r)==10 and r[0]==key and r[6]=='bundle' and all(a in ('*',b) for a,b in zip(r[1:6],['.'.join(release.split('.')[:2]),release,arch,target,kernel]))]
    if len(bundles)==1:
     reports[key]=('安装时配置官方订阅 · 需软件源可访问' if key=='nikki' else '内置安装包 '+bundles[0][7]+' · 下载时校验 SHA256')
     continue
   if not latest:
    if key=='oaf':
     raise ValueError('当前软件源无 OAF；内置清单暂无匹配 '+release+' / '+target+' / 内核 '+kernel+' 的安装包')
    raise ValueError('当前软件源或内置清单无匹配包')
   if complete and key!='oaf':
    changes={p:v for p,v in latest.items() if newer(pm,v,installed[p])}
   if reports is not None:
    prefix=('仓库固定版本 ' if key=='device-routing' and asset and '/raw/' in asset[8]
            else '清单版本 ' if asset and key!=RULES else '最新版本 ')
    missing=[p for p in pkgs if p not in latest and not p.startswith('kmod-')]
    reports[key]=prefix+', '.join(p+'='+v for p,v in latest.items())+(' · 缺少 '+', '.join(missing) if missing else '')+(' · 手动维护' if key=='oaf' else '')
  except (ValueError,KeyError,TypeError,AttributeError,OSError,subprocess.SubprocessError) as exc:
   detail=str(exc)
   if isinstance(exc,subprocess.CalledProcessError):
    detail=' '.join(exc.cmd[:2])+' 退出码 '+str(exc.returncode)
    if exc.cmd[0]=='curl':
     detail='GitHub '+{6:'域名解析失败',7:'连接失败',22:'HTTP 请求失败',28:'请求超时',35:'TLS 握手失败',60:'证书校验失败'}.get(exc.returncode,detail)
   reason='检查失败 · '+detail.replace('|','/').replace(chr(10),' ')[:240]
   print(key,reason,file=sys.stderr)
   if reports is not None:reports[key]=reason
   continue
  if changes:
   item=dict(current={p:installed[p] for p in pkgs},changes=changes,asset=asset)
   item['token']=hashlib.sha256(json.dumps(item,sort_keys=True).encode()).hexdigest()
   result[key]=item
 return result
def main():
 op,pm,release,arch,target,kernel,source,*args=sys.argv[1:]
 global proxy
 proxy=source.endswith("+proxy")
 source=source.split("+")[0]
 installed=dict(x.split()[:2] for x in sys.stdin if len(x.split())>=2)
 if op=='release-asset':
  key=args[0] if args else ''
  if key not in RELEASES:sys.exit('不支持此 Release 软件包')
  try:ver,row=github_asset(key,pm,release,arch,target)
  except (ValueError,OSError,subprocess.SubprocessError) as exc:sys.exit('无法确定安装包：'+str(exc))
  print('|'.join(row))
  return
 if op=='firewall-assets':
  print('|'.join(firewall_asset(pm,release,arch,target,kernel)))
  return
 if op=='oaf-assets':
  try: result=oaf_assets(pm,release,arch,target,kernel,installed)
  except (ValueError,OSError,subprocess.SubprocessError) as exc:sys.exit('无法确定 OAF 安装包：'+str(exc))
  for row in result:print('|'.join(row))
  return
 if op=='rules':
  ver,row=rules_asset(pm,release,arch,target)
  if PACKAGE in installed:sys.exit('已安装，请检查更新')
  print('|'.join(row))
  return
 stamp,data,reports=0,{},{}
 if CACHE.exists():
  saved=json.loads(CACHE.read_text())
  stamp,data=saved[:2]
  if len(saved)>2:reports=saved[2]
 if op=='check':
  only=args[0] if args and args[0] not in ('','all') else None
  feed=None
  if source!='skip':
   try:feed=readfeed(pm)
   except (ValueError,TypeError,OSError,subprocess.SubprocessError) as exc:print('读取软件源失败',exc,file=sys.stderr)
  notes={}
  fresh=plans(pm,release,arch,target,kernel,feed,installed,only,notes)
  now=time.time()
  if not only or not reports:data,reports={},{}
  for key,msg in notes.items():
   data.pop(key,None)
   if source=='failed' and key not in ('mosdns-rules',) and (msg.startswith('最新版本') or '软件源' in msg):
    msg+=' · 部分源刷新失败，索引可能过期'
   reports[key]=[now,msg]
  data.update(fresh)
  tmp=CACHE.with_suffix('.new')
  tmp.write_text(json.dumps([now,data,reports]))
  tmp.replace(CACHE)
  print('本轮可更新应用数量',len(fresh),'检查失败',sum(m.startswith('检查失败') for m in notes.values()))
  return
 if not stamp:
  if op=='verify':sys.exit('更新记录缺失')
  return
 if op=='verify':
  key,token=args
  if key not in data or token!=data[key]['token'] or any(not same_installed_version(key,installed.get(p),v) for p,v in data[key]['changes'].items()):sys.exit('安装后版本与预期不一致，请刷新检查')
  return
 if not 0<=time.time()-stamp<1800:return
 if op=='show':
  for key,(at,msg) in reports.items():
   if 0<=time.time()-at<1800:print('report',key,msg,sep='|')
 for key,item in data.items():
  if not 0<=time.time()-reports.get(key,[stamp])[0]<1800:continue
  if any(installed.get(p)!=v for p,v in item['current'].items()):continue
  if op=='show':
   print('update',key,item['token'],', '.join(p+' '+installed[p]+' → '+v for p,v in item['changes'].items()),sep='|')
  elif args==[key,item['token']]:
   try:feed=None if item['asset'] else readfeed(pm)
   except (ValueError,TypeError,OSError,subprocess.SubprocessError) as exc:sys.exit('读取软件源失败 '+str(exc))
   if plans(pm,release,arch,target,kernel,feed,installed,key).get(key)!=item:sys.exit('版本已变化，请重新检查')
   if item['asset']:print('|'.join(item['asset']))
   else:
    for p,v in item['changes'].items():print(p+'='+v)
   return
if __name__=='__main__':main()
