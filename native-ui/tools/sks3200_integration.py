"""Add documented SKS3200-8E1X and SKS3200M manual profiles to the r50 panel.

This profile does not implement a switch login or poll vendor endpoints.
It provides a model inventory and imports manually supplied dynamic FDB rows.
"""
from pathlib import Path


def replace_once(path: Path, old: str, new: str) -> None:
    source = path.read_text(encoding="utf-8")
    if source.count(old) != 1:
        raise ValueError(f"SKS3200 integration anchor missing in {path}: {old[:100]!r}")
    path.write_text(source.replace(old, new, 1), encoding="utf-8")


def attach(root: Path) -> None:
    config = root / "usr/share/tgeek-panel/switch-config.lua"
    rpc = root / "usr/libexec/rpcd/tgeek.switches"
    topology = root / "usr/share/tgeek-panel/topology-snmp.lua"
    access = root / "usr/share/tgeek-panel/topology-access.lua"
    ui = root / "www/luci-static/resources/tgeek/switches.js"

    replace_once(config, "function M.normalize(v)\n", '''-- The manual presents MAC, type, port, VLAN ID. Keep generic input's
-- established MAC/VLAN/port order for two- and three-column rows.
-- Only dynamic entries are safe as hints to current forwarding paths.
function M.sks3200_fdb(value)
 if type(value)~='string' or #value>3500 then return end
 local rows={}
 for line in value:gmatch('[^\\r\\n]+')do
  line=line:match('^%s*(.-)%s*$')
  local header=line:gsub('[%s,]+',''):lower()
  if line~='' and header~='mac地址类型端口vlanid' and header~='macaddresstypeportvlanid'then
   local m,kind,p,vid=line:match('^(%S+)[%s,]+([^%s,]+)[%s,]+(%d+)[%s,]+(%d+)$')
   if m then
    if kind~='动态' and kind:lower()~='dynamic'then return end
    line=m..' '..vid..' '..p
   end
   rows[#rows+1]=line
  end
 end
 local normalized=M.web_fdb(table.concat(rows,'\\n'))
 if not normalized then return end
 for row in normalized:gmatch('[^\\n]+')do
  local p=row:match('^%S+ %d+ (%d+)$')or row:match('^%S+ (%d+)$')
  if not p or tonumber(p)<1 or tonumber(p)>9 then return end
 end
 return normalized
end
-- SKS3200M's manual shows No. / MAC / VLAN / type / port, a different
-- order from SKS3200-8E1X. Never infer the order of ambiguous numeric data.
function M.sks3200m_fdb(value)
 if type(value)~='string' or #value>3500 then return end
 local rows={}
 for line in value:gmatch('[^\\r\\n]+')do
  line=line:match('^%s*(.-)%s*$')
  local header=line:gsub('[%s,]+',''):lower()
  if line~='' and header~='序号mac地址vlanid类型端口' and header~='mac地址vlanid类型端口'
   and header~='no.macaddressvlanidtypeport' and header~='macaddressvlanidtypeport'then
   local m,vid,kind,p=line:match('^%d+[%s,]+(%S+)[%s,]+(%d+)[%s,]+([^%s,]+)[%s,]+(%d+)$')
   if not m then m,vid,kind,p=line:match('^(%S+)[%s,]+(%d+)[%s,]+([^%s,]+)[%s,]+(%d+)$')end
   if m then
    if kind~='动态' and kind:lower()~='dynamic'then return end
    line=m..' '..vid..' '..p
   end
   rows[#rows+1]=line
  end
 end
 local normalized=M.web_fdb(table.concat(rows,'\\n'))
 if not normalized then return end
 for row in normalized:gmatch('[^\\n]+')do
  local p=row:match('^%S+ %d+ (%d+)$')or row:match('^%S+ (%d+)$')
  if not p or tonumber(p)<1 or tonumber(p)>9 then return end
 end
 return normalized
end
function M.normalize(v)
''')
    replace_once(config, "  n.web_fdb=M.web_fdb(v.web_fdb or '')", '''  n.web_model=v.web_model or ''
  if n.web_model~='' and n.web_model~='sks3200-8e1x' and n.web_model~='sks3200m-8gpy1xf'then return end
  if n.web_model=='sks3200-8e1x'then n.web_fdb=M.sks3200_fdb(v.web_fdb or '')
  elseif n.web_model=='sks3200m-8gpy1xf'then n.web_fdb=M.sks3200m_fdb(v.web_fdb or '')
  else n.web_fdb=M.web_fdb(v.web_fdb or '')end''')

    replace_once(rpc, '"web_auth":"","web_refresh":true},"remove"',
                 '"web_auth":"","web_refresh":true,"web_model":""},"remove"')
    replace_once(rpc, "web_url=n.web_url,web_auth=n.web_auth,", "web_url=n.web_url,web_auth=n.web_auth,web_model=n.web_model,")
    replace_once(rpc, "local normalized=cfg.web_fdb(entry.web_fdb or '')", '''local normalized
  if entry.web_model=='sks3200-8e1x'then normalized=cfg.sks3200_fdb(entry.web_fdb or '')
  elseif entry.web_model=='sks3200m-8gpy1xf'then normalized=cfg.sks3200m_fdb(entry.web_fdb or '')
  else normalized=cfg.web_fdb(entry.web_fdb or '')end''')
    replace_once(rpc, "检查管理 IPv4、认证配置或 MAC 表格式（最多 80 条）",
                 "检查管理 IPv4、认证配置或 MAC 表格式（最多 80 条；兮克仅动态表项、端口 1–9）")

    replace_once(topology, " sw.web=true\n sw.web_url=meta.web_url", ''' sw.web=true
 if meta.web_model=='sks3200-8e1x' or meta.web_model=='sks3200m-8gpy1xf'then
  sw.sks3200_manual=true
  local model=meta.web_model=='sks3200m-8gpy1xf'and 'SKS3200M-8GPY1XF'or 'SKS3200-8E1X'
  sw.description='兮克 '..model..'（手动选择）'
  if sw.label==''then sw.name='兮克 '..model end
  for i=1,9 do
   sw.ports['web'..i]={name='端口 '..i..(i==9 and ' · SFP+' or ' · RJ45'),mapping='model_inventory'}
  end
  -- A documented chassis layout is not an observation or a live MAC table.
  sw.available=false
 end
 sw.web_url=meta.web_url''')
    replace_once(topology, "   sw.ports[idx]={name='Web 端口 '..p,mapping='web_reported'}", '''   sw.ports[idx]=sw.ports[idx]or {name='Web 端口 '..p}
   sw.ports[idx].mapping='web_reported' ''')
    replace_once(topology, " sw.available=next(sw.ports)~=nil\n return sw\nend\nfunction M.merge", 
                 " sw.available=next(sw.fdb)~=nil\n return sw\nend\nfunction M.merge")
    replace_once(topology, "evidence=s.web and 'Web 页面报告的端口号；机箱端口映射待核实'or p.mapping==",
                 "evidence=s.web and (p.mapping=='model_inventory'and '型号预设端口；未读取实际状态或连接关系'or 'Web MAC 表报告的端口号；物理连线仍需核实')or p.mapping==")
    replace_once(topology, "sources={s.web and 'Web MAC 表快照'or p.mapping==",
                 "sources={s.web and (p.mapping=='model_inventory'and '型号端口预设'or 'Web MAC 表快照')or p.mapping==")
    replace_once(topology, "kind='client',label=m,state='sampled',link='reachability',",
                 "kind='client',label=m,state=s.sks3200_manual and 'web_fdb_only'or 'sampled',link='reachability',")
    replace_once(topology, "   if c.s.web then n.info.connection_medium='unresolved';n.info.web_fdb_at=c.s.sampled_at end",
                 "   if c.s.web then n.info.connection_medium='unresolved';n.info.web_fdb_at=c.s.sampled_at; if c.s.sks3200_manual then n.info.sks3200_snapshot_at=c.s.sampled_at;n.link='inference';n.evidence='手动导入的动态 MAC 表快照表明此端口的下游转发路径；不证明直接连接或在线' end end")
    replace_once(topology, "  if #active>=2 and not known then\n   local g=add({id='group:'..p..':shared-fdb'", '''  local manual={};for _,n in ipairs(clients)do if n.info.sks3200_snapshot_at then manual[#manual+1]=n end end
  if #manual>=2 and not known then
   local g=add({id='group:'..p..':shared-web-snapshot',parent=p,kind='group',label='下游设备 · 接入待辨',state='unknown',link='inference',evidence='手动 MAC 表快照中有多个地址位于同一端口下游；不证明在线或直接连接',info={shared_downstream=true}})
   if g then for _,n in ipairs(manual)do n.parent=g.id;n.info.shared_downstream_id=g.id end end
  elseif #active>=2 and not known then
   local g=add({id='group:'..p..':shared-fdb' ''')
    replace_once(topology, "local g=add({id='group:'..p..':shared-fdb' ,", "local g=add({id='group:'..p..':shared-fdb',")
    replace_once(access, "  elseif not active then\n   if n.link=='remembered' then", '''  elseif not active and n.link~='remembered' and i.switch_port and type(i.sks3200_snapshot_at)=='number'
   and i.sks3200_snapshot_at>0 and i.sks3200_snapshot_at<=out.sampled_at
   and out.sampled_at-i.sks3200_snapshot_at<86400 then
   -- A manually imported dynamic entry is a snapshot, not proof of online state.
   n.state='web_fdb_only'
  elseif not active then
   if n.link=='remembered' then''')

    replace_once(ui, "'web_fdb','terminal_ports','web_auth','web_refresh'];", "'web_fdb','terminal_ports','web_auth','web_refresh','web_model'];")
    replace_once(ui, "   const fdb=E('textarea'", '''   const webModel=E('select',{},[E('option',{value:''},'通用 Web 交换机'),E('option',{value:'sks3200-8e1x'},'兮克 SKS3200-8E1X · 手动导入'),E('option',{value:'sks3200m-8gpy1xf'},'兮克 SKS3200M-8GPY1XF · 手动导入')]);
   webModel.value=row.web_model||'';
   const modelHelp=E('p',{},'SKS3200：1–8 号为 RJ45，9 号为 SFP+；这是型号预设，实际链路和速率未知。可粘贴手册中的 MAC / 类型 / 端口 / VLAN ID 动态表项。V2.0.x 与 V20.0.8 的自动接口尚未验证。手册提示 MAC 查找期间可能与设备中断通信。');
   const modelMHelp=E('p',{},'SKS3200M：1–8 号为 RJ45，9 号为 SFP+，链路和速率未知。可粘贴手册中的序号 / MAC / VLAN ID / 类型 / 端口动态表项；V10.9.8 页面与自动接口尚未实机验证。手册提示 MAC 查找等待期间可能与设备中断通信。');
   const modelToggle=()=>{modelHelp.hidden=webModel.value!=='sks3200-8e1x';modelMHelp.hidden=webModel.value!=='sks3200m-8gpy1xf';};
   webModel.addEventListener('change',modelToggle);modelToggle();
   const fdb=E('textarea' ''')
    # Remove the artificial trailing space from the anchor to keep the call valid.
    replace_once(ui, "const fdb=E('textarea' ,", "const fdb=E('textarea',")
    replace_once(ui, "inputRow('管理网址',webUrl),inputRow('Web 认证',webAuth)",
                 "inputRow('管理网址',webUrl),inputRow('设备型号',webModel),modelHelp,modelMHelp,inputRow('Web 认证',webAuth)")
    replace_once(ui, "terminalPorts.value,webAuth.value,webRefresh.checked)", "terminalPorts.value,webAuth.value,webRefresh.checked,webModel.value)")
    replace_once(ui, "(row.version==='web'?' · Web':' · SNMP '+row.version)",
                 "(row.version==='web'?' · Web'+(row.web_model==='sks3200-8e1x'?' · 兮克 SKS3200-8E1X':row.web_model==='sks3200m-8gpy1xf'?' · 兮克 SKS3200M-8GPY1XF':''):' · SNMP '+row.version)")
