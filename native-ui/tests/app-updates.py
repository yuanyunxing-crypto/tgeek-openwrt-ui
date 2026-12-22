from pathlib import Path
import subprocess,runpy,tempfile,sys,io,json,time,contextlib
from unittest.mock import patch
root=Path(__file__).resolve().parents[1]/'packages/luci-app-tgeek-ui/root'
g=runpy.run_path(str(root/'usr/libexec/tgeek-app-updates.py'))['main'].__globals__
g['ROOT']=root/'usr/share/tgeek-ui'
def feed_query(*args):
 if args==('opkg','list'):return 'sqm - 1.0-r3 - test'
 assert args[:9]==('apk','query','--from','repositories','--all-matches','--format','json','--fields','name,version'),args
 assert 'luci-app-sqm' in args and 'luci-app-ttyd' in args
 return json.dumps([{'name':'luci-app-sqm','version':'1.0-r3'},
                    {'name':'luci-app-sqm','version':'1.0-r4'},
                    {'name':'luci-app-ttyd','version':'26.354.63118~5387366'},
                    {'name':'not-in-catalog','version':'1.0-r1'},
                    {'name':'luci-app-sqm','version':'invalid version'}])
with patch.dict(g,run=feed_query):
 assert g['readfeed']('apk')=={'luci-app-sqm':['1.0-r3','1.0-r4'],'luci-app-ttyd':['26.354.63118~5387366']}
 assert g['readfeed']('opkg')=={'sqm':['1.0-r3']}
g['download']=lambda url:'{}'
g['newer']=lambda pm,a,b: int(a.split('r')[-1])>int(b.split('r')[-1])
for pm,rel in [('apk','25.12.6'),('opkg','24.10.8')]:
 with tempfile.TemporaryDirectory() as d:
  g['CACHE']=Path(d)/'plans'
  g['readfeed']=lambda pm:{'luci-app-sqm':['1.0-r1','1.0-r3']}
  def call(op,key='',token='',v='2'):
   buf=io.StringIO()
   with patch.object(sys,'argv',['test',op,pm,rel,'x86_64','x86_64','6','ok',key,token]),patch.object(sys,'stdin',io.StringIO('tgeek-dns-engine 2.1.0-r4\nluci-app-sqm 1.0-r'+v+'\n')),contextlib.redirect_stdout(buf):
    g['main']()
   return buf.getvalue()
  call('check')
  out=call('show')
  assert 'tgeek-dns-engine' not in out and '1.0-r3' in out and '1.0-r1' not in out
  token=json.loads(g['CACHE'].read_text())[1]['sqm']['token']
  assert not call('apply','sqm','fake')
  assert not call('apply','sqm',token,'5')
  assert 'luci-app-sqm=1.0-r3' in call('apply','sqm',token,'2')
  call('verify','sqm',token,'3')
  with patch.object(time,'time',return_value=time.time()+1900):assert not call('show')
print('Application upgrade tests passed')

for pm,rel,suffix in [('apk','25.12.6','-1.0.4-r1.apk'),('opkg','24.10.8','_1.0.4-r1_all.ipk')]:
 pkg=g['PACKAGE']
 name=pkg+suffix
 meta=dict(tag_name='v1.0.4',draft=False,prerelease=False,assets=[dict(name=name,digest='sha256:'+'a'*64),dict(name='SHA256SUMS')])
 manifest='a'*64+'  '+name
 g['download']=lambda url:json.dumps([meta]) if '/releases?' in url else manifest
 g['newer']=lambda pm,a,b:a>b
 with tempfile.TemporaryDirectory() as folder:
  g['CACHE']=Path(folder)/'plans'
  def invoke(op,v='',token='',target='x86_64',scope='all'):
   buf=io.StringIO()
   with patch.object(sys,'argv',['test',op,pm,rel,'x86_64',target,'6','ok',scope if op=='check' else 'mosdns-rules',token]),patch.object(sys,'stdin',io.StringIO((pkg+' '+v+'\n' if v else '')+'luci-app-sqm 1.0-r2\n')),contextlib.redirect_stdout(buf):
    g['main']()
   return buf.getvalue()
  assert '/releases/download/v1.0.4/'+name in invoke('rules')
  invoke('check','1.0.3-r1')
  item=json.loads(g['CACHE'].read_text())[1]['mosdns-rules']
  assert '1.0.4-r1' in invoke('show','1.0.3-r1')
  assert name in invoke('apply','1.0.3-r1',item['token'])
  assert not invoke('apply','1.0.3-r1','bad')
  invoke('verify','1.0.4-r1',item['token'])
  for v in ['1.0.4-r1','1.0.5-r1']:
   invoke('check',v)
   assert 'update|mosdns-rules|' not in invoke('show',v)
  with patch.dict(g,readfeed=lambda pm:(_ for _ in ()).throw(subprocess.CalledProcessError(1,pm))):
   invoke('check','1.0.0-r9')
   out=invoke('show','1.0.0-r9')
   assert 'update|mosdns-rules|' in out and 'report|sqm|检查失败' in out
  invoke('check','1.0.0-r9',scope='sqm')
  out=invoke('show','1.0.0-r9')
  assert 'update|mosdns-rules|' in out and 'update|sqm|' in out
  for case in ['digest','target']:
   meta['prerelease']=False
   meta['assets'][0]['digest']='sha256:'+('b' if case=='digest' else 'a')*64
   invoke('check','1.0.3-r1',target='arm' if case=='target' else 'x86_64')
   out=invoke('show','1.0.3-r1')
   assert 'update|mosdns-rules|' not in out and 'update|sqm|' in out and '检查失败' in out
print('Rules install, stable updates and rejection tests passed')


# Dynamic GitHub Release assets: exact OS/architecture match and mandatory API SHA256.
assert 'dns-engine' not in (g['ROOT']/'catalog.tsv').read_text()
for key,pm,rel,pkg,name,version in [
 ('login','apk','25.12.6','luci-app-tgeek-login','luci-app-tgeek-login_1.3.0_openwrt-25.12.6_x86_64.apk','1.3.0'),
 ('login','opkg','24.10.8','luci-app-tgeek-login','luci-app-tgeek-login_1.3.0_openwrt-24.10.8_x86_64.ipk','1.3.0'),
 ('ddns','apk','25.12.6','luci-app-tgeekddns','luci-app-tgeekddns-0.3.2-r4.apk','0.3.2-r4'),
 ('ddns','opkg','24.10.8','luci-app-tgeekddns','luci-app-tgeekddns_0.3.2-1_all.ipk','0.3.2-1'),
 ('wan-guard','apk','25.12.6','luci-app-tgeek-wan-guard','luci-app-tgeek-wan-guard-1.3.0-r1.apk','1.3.0-r1'),
 ('wan-guard','opkg','24.10.8','tgeek-wan-guard','tgeek-wan-guard_1.3.0_all.ipk','1.3.0')
]:
 repo=g['RELEASES'][key][0]
 meta={'tag_name':'v1.3.0','draft':False,'prerelease':False,'assets':[{'name':name,'digest':'sha256:'+'c'*64}]}
 g['download']=lambda url,m=meta:json.dumps([m])
 got,row=g['github_asset'](key,pm,rel,'x86_64','x86_64')
 assert got==version and row[7]==name and row[9]=='c'*64
 bad=dict(meta);bad['assets']=[{'name':name}]
 g['download']=lambda url,m=bad:json.dumps([m])
 try:g['github_asset'](key,pm,rel,'x86_64','x86_64');raise AssertionError('missing digest accepted')
 except ValueError:pass
 bad=dict(meta);bad['prerelease']=True
 g['download']=lambda url,m=bad:json.dumps(m)
 try:g['github_asset'](key,pm,rel,'x86_64','x86_64');raise AssertionError('preview without matching digest accepted')
 except ValueError:pass
print('Dynamic TGEEK Release asset tests passed')

# If no Release exists, only the explicitly pinned repository package is used.
g['download']=lambda url: (_ for _ in ()).throw(subprocess.CalledProcessError(22,['curl'])) if '/releases?' in url else '{}'
ver,row=g['github_asset']('device-routing','apk','25.12.7','x86_64','x86_64')
assert ver=='0.1.8-r1' and row[7]=='luci-app-tgeek-nikki-0.1.8-r1.apk'
assert row[9]=='7e5e1f431df8d1b35fa81268abaaa931cc76aaa1b67c01780d4ba4c7d33efb39'
assert '/b18ec0c34d26ced40a975b3217cf205bea5c9e9d/' in row[8]
ver,row=g['github_asset']('device-routing','opkg','24.10.8','x86_64','x86_64')
assert ver=='0.1.8-1' and row[7]=='luci-app-tgeek-nikki_0.1.8-1_all.ipk'
try:g['github_asset']('device-routing','apk','25.12.7','aarch64_generic','x86_64');raise AssertionError('unvalidated architecture accepted')
except ValueError:pass

# Unsigned APKs are never selected when a signed asset is available.
g['download']=lambda url:json.dumps([{'tag_name':'v0.1.8','draft':False,'prerelease':True,'assets':[
 {'name':'luci-app-tgeek-nikki-0.1.8-r1-unsigned.apk','digest':'sha256:'+'d'*64},
 {'name':'luci-app-tgeek-nikki-0.1.8-r1.apk','digest':'sha256:'+'e'*64}
]}])
ver,row=g['github_asset']('device-routing','apk','25.12.6','x86_64','x86_64')
assert row[7]=='luci-app-tgeek-nikki-0.1.8-r1.apk' and row[9]=='e'*64


# Development preview Releases are eligible when they are the newest matching build.
preview={'tag_name':'v1.3.1-preview.2','draft':False,'prerelease':True,'published_at':'2026-12-21T00:00:00Z','assets':[
 {'name':'luci-app-tgeek-login_1.3.1-preview.2_openwrt-25.12.6_x86_64.apk','digest':'sha256:'+'f'*64}
]}
stable={'tag_name':'v1.3.0','draft':False,'prerelease':False,'published_at':'2026-12-20T00:00:00Z','assets':[
 {'name':'luci-app-tgeek-login_1.3.0_openwrt-25.12.6_x86_64.apk','digest':'sha256:'+'a'*64}
]}
g['download']=lambda url:json.dumps([preview,stable])
ver,row=g['github_asset']('login','apk','25.12.6','x86_64','x86_64')
assert ver=='1.3.1-preview.2' and row[7].startswith('luci-app-tgeek-login_1.3.1-preview.2')
# Draft releases are excluded even when newer than a preview.
draft=dict(preview,tag_name='v9.9.9-preview.1',draft=True)
g['download']=lambda url:json.dumps([draft,preview,stable])
ver,row=g['github_asset']('login','apk','25.12.6','x86_64','x86_64')
assert ver=='1.3.1-preview.2'
print('Stable and development preview Release selection tests passed')


# Exercise actual repository naming conventions, including Release tags with a v prefix.
for key,pm,rel,arch,target,asset,ver in [
 ('login','apk','25.12.6','x86_64','x86_64','luci-app-tgeek-login_1.3.0_openwrt-25.12.6_x86_64.apk','1.3.0'),
 ('login','opkg','24.10.8','x86_64','x86_64','luci-app-tgeek-login_1.3.0_openwrt-24.10.8_x86_64.ipk','1.3.0'),
 ('ddns','apk','25.12.6','x86_64','x86_64','luci-app-tgeekddns-0.3.2-r4.apk','0.3.2-r4'),
 ('ddns','opkg','24.10.8','x86_64','x86_64','luci-app-tgeekddns_0.3.2-1_all.ipk','0.3.2-1'),
 ('wan-guard','apk','25.12.6','x86_64','x86_64','luci-app-tgeek-wan-guard-1.3.0-r1.apk','1.3.0-r1'),
 ('wan-guard','opkg','24.10.8','x86_64','x86_64','tgeek-wan-guard_1.3.0_all.ipk','1.3.0')
]:
 meta={'tag_name':'v1.3.0','draft':False,'prerelease':False,'assets':[{'name':asset,'digest':'sha256:'+'b'*64}]}
 g['download']=lambda url,m=meta:json.dumps([m])
 got,row=g['github_asset'](key,pm,rel,arch,target)
 assert got==ver and row[7]==asset
print('Real repository asset naming tests passed')


# Firewall Fix must resolve the right branch-specific Release asset and remain staged/scripted.
for pm,rel,arch,target,kernel,tag,name,kind in [
 ('opkg','24.10.8','x86_64','x86_64','6.6.119','V1.4.8','TGEEK-Firewall-Fix-V1.4.8.tar.gz','stage'),
 ('apk','25.12.6','x86_64','x86_64','6.12.112','TGEEK-Docker-Firewall-Fix-V1.1.3','TGEEK-Docker-Firewall-Fix-V1.1.3.tar.gz','script'),
 ('apk','25.12.7','x86_64','x86_64','6.12.122','TGEEK-Docker-Firewall-Fix-V1.1.3','TGEEK-Docker-Firewall-Fix-V1.1.3.tar.gz','stage')
]:
 meta={'tag_name':tag,'draft':False,'prerelease':False,'assets':[{'name':name,'digest':'sha256:'+'9'*64}]}
 g['download']=lambda url,m=meta:json.dumps([m])
 row=g['firewall_asset'](pm,rel,arch,target,kernel)
 assert row[6]==kind and row[7]==name and row[9]=='9'*64
try:g['firewall_asset']('apk','25.12.6','aarch64_generic','aarch64_generic','6.12.112');raise AssertionError('unsupported Firewall target accepted')
except ValueError:pass
g['download']=lambda url:(_ for _ in ()).throw(subprocess.CalledProcessError(22,['curl']))
row=g['firewall_asset']('apk','25.12.7','x86_64','x86_64','6.12.122')
assert g['firewall_pinned_used'] and row[6]=='stage' and row[7]=='TGEEK-Docker-Firewall-Fix-V1.1.3.tar.gz'
assert row[9]=='cb1fc1c017591863e652a0cecd89a05441a5a69aa026d0bd2e9a4b131ffab28b'
report={}
g['plans']('apk','25.12.7','x86_64','x86_64','6.12.122',None,{},only='firewall-fix',reports=report)
assert report['firewall-fix'].startswith('仓库固定版本 ') and '仅暂存' in report['firewall-fix']
print('Firewall Fix Release detection tests passed')


# The pinned Nikki fallback must not block another application's update plan.
with tempfile.TemporaryDirectory() as folder:
 folder=Path(folder)
 (folder/'catalog.tsv').write_text(
  'device-routing|package|luci-app-tgeek-nikki|-|-|Nikki Device Routing\n'
  'ddns|package|luci-app-tgeekddns|-|-|TGEEK DDNS\n')
 oldroot=g['ROOT']; olddownload=g['download']; oldnewer=g['newer']
 g['ROOT']=folder
 def isolated_download(url):
  if 'tgeek-nikki-device-routing' in url:raise subprocess.CalledProcessError(22,['curl'])
  return json.dumps([{'tag_name':'v0.3.3','draft':False,'prerelease':True,'assets':[
   {'name':'luci-app-tgeekddns-0.3.3-r1.apk','digest':'sha256:'+'8'*64}
  ]}])
 g['download']=isolated_download
 g['newer']=lambda pm,new,old:new!=old
 reports={}
 result=g['plans']('apk','25.12.6','x86_64','x86_64','6.12.112',None,
  {'luci-app-tgeek-nikki':'0.1.8-r1','luci-app-tgeekddns':'0.3.2-r4'},reports=reports)
 assert 'ddns' in result and 'device-routing' not in result
 assert reports['device-routing'].startswith('仓库固定版本 ') and '0.3.3-r1' in reports['ddns']
 g['ROOT']=oldroot;g['download']=olddownload;g['newer']=oldnewer
print('Independent plugin failure isolation tests passed')


# Login release SDK filenames may target another patch in the same supported
# 24.10/25.12 series, but never another series or architecture.
def login_meta(assets):
 return {'tag_name':'v1.3.1','draft':False,'prerelease':False,
         'assets':[{'name':name,'digest':'sha256:'+'c'*64} for name in assets]}
apk6='luci-app-tgeek-login_1.3.1_openwrt-25.12.6_x86_64.apk'
apk7='luci-app-tgeek-login_1.3.1_openwrt-25.12.7_x86_64.apk'
arm='luci-app-tgeek-login_1.3.1_openwrt-25.12.6_aarch64_cortex-a53.apk'
other='luci-app-tgeek-login_1.3.1_openwrt-25.13.0_x86_64.apk'
g['download']=lambda _:json.dumps([login_meta([apk6])])
ver,row=g['github_asset']('login','apk','25.12.7','x86_64','x86_64')
assert ver=='1.3.1' and row[7]==apk6
g['download']=lambda _:json.dumps([login_meta([apk6,apk7,arm])])
ver,row=g['github_asset']('login','apk','25.12.7','x86_64','x86_64')
assert row[7]==apk7
for names,arch in [([arm],'x86_64'),([other],'x86_64'),([apk6],'aarch64_cortex-a53'),([apk6,apk7],'x86_64')]:
 g['download']=lambda _,n=names:json.dumps([login_meta(n)])
 try:
  g['github_asset']('login','apk','25.12.8',arch,arch)
  raise AssertionError('incompatible or ambiguous Login asset accepted')
 except ValueError:pass
g['download']=lambda _:json.dumps([login_meta([apk6])])
buf=io.StringIO()
with patch.object(sys,'argv',['test','release-asset','apk','25.12.7','x86_64','x86_64','6.12.122','skip','login','none']),patch.object(sys,'stdin',io.StringIO()),contextlib.redirect_stdout(buf):
 g['main']()
assert apk6 in buf.getvalue() and ('c'*64) in buf.getvalue()
print('Login same-series, architecture, exact-match and dynamic install tests passed')

# Uninstalled bundle-based applications are not incorrectly described as
# absent when their supported verified installation path exists.
g['ROOT']=root/'usr/share/tgeek-ui'
for app,expected in [('nikki','安装时配置官方订阅'),('mosdns-base','内置安装包')]:
 reports={}
 g['plans']('apk','25.12.7','x86_64','x86_64','6.12.122',{}, {},only=app,reports=reports)
 assert expected in reports[app] and not reports[app].startswith('检查失败'),reports
print('Uninstalled bundle availability reporting tests passed')

# An unvalidated patch release may only be staged, not auto-applied.
row=g['firewall_asset']('apk','25.12.7','x86_64','x86_64','6.12.122')
assert row[6]=='stage'
try:g['firewall_asset']('apk','25.12.8','x86_64','x86_64','6.12.122');raise AssertionError('unlisted Firewall Fix target accepted')
except ValueError:pass
print('Kernel-bound Firewall Fix remains restricted')

# The SDK appends a package revision that is absent in the Login asset filename.
assert g['same_installed_version']('login','1.3.1-r1','1.3.1')
assert g['same_installed_version']('login','1.3.1-1','1.3.1')
assert not g['same_installed_version']('login','1.3.0-r1','1.3.1')
assert not g['same_installed_version']('login','1.3.10-r1','1.3.1')
assert not g['same_installed_version']('ddns','1.3.1-r1','1.3.1')
print('Login native package revisions accepted only for the selected release')

with tempfile.TemporaryDirectory() as folder:
 g['CACHE']=Path(folder)/'plans'
 token='a'*64
 g['CACHE'].write_text(json.dumps([time.time(),{'login':{'token':token,'changes':{'luci-app-tgeek-login':'1.3.1'}}},{}]))
 def verify_login(installed):
  with patch.object(sys,'argv',['test','verify','apk','25.12.7','x86_64','x86_64','6.12.122','ok','login',token]),patch.object(sys,'stdin',io.StringIO('luci-app-tgeek-login '+installed+'\n')):
   return g['main']()
 verify_login('1.3.1-r1')
 try:
  verify_login('1.3.0-r1')
  raise AssertionError('Wrong installed Login version accepted')
 except SystemExit:pass
print('Login update completion verifies installed upstream version')

# OAF selection follows the full installed kernel ABI, including future
# version releases, and requires all packages and the release signing key.
oldroot=g['ROOT']; oldreleases=g['github_releases']
with tempfile.TemporaryDirectory() as folder:
 g['ROOT']=Path(folder)
 (g['ROOT']/'assets.tsv').write_text('')
 for rel,kver,abi in [
  ('25.12.6','6.12.112','b4125196ecec75391093e1e2edeba490'),
  ('25.12.7','6.12.122','4ccadfe0a10b67abfe7925d582844108'),
  ('25.12.8','6.12.130','a'*32)
 ]:
  tag='oaf-v7.0.2-ow'+rel+'-x86_64-k'+kver+'-a'+abi
  names=['kmod-oaf-'+kver+'-r1.apk','appfilter-7.0.2-r1.apk',
         'luci-app-oaf-7.0-r2.apk','luci-i18n-oaf-zh-cn.apk','tgeek-oaf-'+rel+'.pem']
  assets=[{'name':n,'digest':'sha256:'+'d'*64} for n in names]
  g['github_releases']=lambda repo,t=tag,a=assets:[{'tag_name':t,'assets':a,'draft':False}]
  current={'kernel':kver+'~'+abi+'-r1'}
  result=g['oaf_assets']('apk',rel,'x86_64','x86_64',kver,current)
  assert {r[7] for r in result}==set(names) and sum(r[6]=='key' for r in result)==1
  for bad in ({'kernel':kver+'~'+'f'*32+'-r1'},{'kernel':kver+'~'+abi+'-r2'},{'kernel':'9.9.9~'+abi+'-r1'},{}):
   try:g['oaf_assets']('apk',rel,'x86_64','x86_64',kver,bad);raise AssertionError('wrong kernel ABI accepted')
   except ValueError:pass
  g['github_releases']=lambda repo,t=tag,a=assets[:-1]:[{'tag_name':t,'assets':a,'draft':False}]
  try:g['oaf_assets']('apk',rel,'x86_64','x86_64',kver,current);raise AssertionError('missing signing key accepted')
  except ValueError:pass
 # A future kernel package revision needs an explicitly corresponding tag.
 g['github_releases']=lambda repo,t=tag,a=assets:[{'tag_name':t+'-kr2','assets':a,'draft':False}]
 assert len(g['oaf_assets']('apk',rel,'x86_64','x86_64',kver,{'kernel':kver+'~'+abi+'-r2'}))==5
 g['ROOT']=oldroot
g['github_releases']=oldreleases
print('OAF matching requires exact platform, kernel ABI and signed release assets')

# A temporary GitHub API failure falls back only to published assets whose
# release tag includes the current full kernel ABI.
g['github_releases']=lambda repo:(_ for _ in ()).throw(subprocess.CalledProcessError(22,['curl']))
for rel,kver,abi in [
 ('25.12.6','6.12.112','b4125196ecec75391093e1e2edeba490'),
 ('25.12.7','6.12.122','4ccadfe0a10b67abfe7925d582844108')
]:
 result=g['oaf_assets']('apk',rel,'x86_64','x86_64',kver,{'kernel':kver+'~'+abi+'-r1'})
 assert len(result)==5 and all('-a'+abi+'/' in r[8] for r in result)
 assert sum(r[6]=='key' for r in result)==1
 try:g['oaf_assets']('apk',rel,'x86_64','x86_64',kver,{'kernel':kver+'~'+'f'*32+'-r1'});raise AssertionError('wrong ABI fallback accepted')
 except ValueError:pass
g['github_releases']=oldreleases
print('OAF API fallback preserves exact kernel ABI')
