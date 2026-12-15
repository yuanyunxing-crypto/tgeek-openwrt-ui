local M=dofile(arg[1])
local function n(id,kind,parent,info,link)return {id=id,kind=kind,parent=parent,info=info or {},link=link or 'learned'}end
local port='switch:192.168.2.253:port:5'
local c=n('c','client',port,{switch_port=port,connection_medium='wired',confirmed_terminal_port=true})
local w=n('w','client','ap',{switch_port=port,connection_medium='wireless',ap_association=true},'wireless')
local h=n('h','client','ap',{last_attachment_medium='wireless'},'remembered')
local d=n('d','client','other',{switch_port='other',connection_medium='wired'})
local out={nodes={n('router','router'),n(port,'switch_port','router'),n('other','switch_port','router'),n('ap','wifi',port),c,w,h,d}}
M.guardApPortBoundary(out)
assert(c.parent=='group:'..port..':ap-pending' and c.info.connection_medium=='unresolved' and not c.info.confirmed_terminal_port)
assert(w.parent=='ap' and w.link=='wireless')
assert(h.parent=='ap' and h.info.connection_medium=='wireless')
assert(d.parent=='other' and d.info.connection_medium=='wired')
print('AP forwarding path boundary passed')
