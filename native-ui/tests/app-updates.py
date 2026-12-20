from pathlib import Path
import runpy,tempfile,sys,io,json,time,contextlib
from unittest.mock import patch
root=Path(__file__).resolve().parents[1]/'packages/luci-app-tgeek-ui/root'
g=runpy.run_path(str(root/'usr/libexec/tgeek-app-updates.py'))['main'].__globals__
g['ROOT']=root/'usr/share/tgeek-ui'
g['newer']=lambda pm,a,b: int(a.split('r')[-1])>int(b.split('r')[-1])
for pm,rel in [('apk','25.12.6'),('opkg','24.10.8')]:
 with tempfile.TemporaryDirectory() as d:
  g['CACHE']=Path(d)/'plans'
  g['readfeed']=lambda pm:{'luci-app-sqm':['1.0-r1','1.0-r3']}
  def call(op,key='',token='',v='3'):
   buf=io.StringIO()
   with patch.object(sys,'argv',['test',op,pm,rel,'x86_64','x86_64','6','ok',key,token]),patch.object(sys,'stdin',io.StringIO('tgeek-dns-engine 2.1.0-r'+v+'\nluci-app-sqm 1.0-r2\n')),contextlib.redirect_stdout(buf):
    g['main']()
   return buf.getvalue()
  call('check')
  out=call('show')
  assert '2.1.0-r4' in out and '1.0-r3' in out and '1.0-r1' not in out
  token=json.loads(g['CACHE'].read_text())[1]['dns-engine']['token']
  assert not call('apply','dns-engine','fake')
  assert not call('apply','dns-engine',token,'5')
  assert 'tgeek-dns-engine' in call('apply','dns-engine',token)
  call('verify','dns-engine',token,'4')
  with patch.object(time,'time',return_value=time.time()+1900):assert not call('show')
  call('check',v='5')
  assert 'dns-engine' not in call('show')
print('Application upgrade tests passed')

for pm,rel,suffix in [('apk','25.12.6','-1.0.4-r1.apk'),('opkg','24.10.8','_1.0.4-r1_all.ipk')]:
 pkg=g['PACKAGE']
 name=pkg+suffix
 meta=dict(tag_name='v1.0.4',draft=False,prerelease=False,assets=[dict(name=name,digest='sha256:'+'a'*64),dict(name='SHA256SUMS')])
 manifest='a'*64+'  '+name
 g['download']=lambda url:json.dumps(meta) if url.endswith('/latest') else manifest
 g['newer']=lambda pm,a,b:a>b
 with tempfile.TemporaryDirectory() as folder:
  g['CACHE']=Path(folder)/'plans'
  def invoke(op,v='',token='',target='x86_64'):
   buf=io.StringIO()
   with patch.object(sys,'argv',['test',op,pm,rel,'x86_64',target,'6','ok','mosdns-rules',token]),patch.object(sys,'stdin',io.StringIO((pkg+' '+v+'\n' if v else '')+'luci-app-sqm 1.0-r2\n')),contextlib.redirect_stdout(buf):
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
   assert 'mosdns-rules' not in invoke('show',v)
  for case in ['digest','preview','target']:
   meta['prerelease']=case=='preview'
   meta['assets'][0]['digest']='sha256:'+('b' if case=='digest' else 'a')*64
   invoke('check','1.0.3-r1',target='arm' if case=='target' else 'x86_64')
   out=invoke('show','1.0.3-r1')
   assert 'mosdns-rules' not in out and 'sqm' in out
print('Rules install, stable updates and rejection tests passed')
