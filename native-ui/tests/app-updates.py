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