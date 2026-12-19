-- Input: visible NX54 station table cells, in display order. No credentials.
return function(root)
 local C=dofile(root..'/adapters/common.lua')
 local function ip(v)
  if type(v)~='string' or not v:match('^%d+%.%d+%.%d+%.%d+$') or v=='0.0.0.0' then return end
  for n in v:gmatch('%d+') do if #n>3 or tonumber(n)>255 then return end end
  return v
 end
 local function number(v,max)
  local n=tonumber(v)
  if n and n>=0 and n<=max then return n end
 end
 return function(rows,now)
  local out=C.base(now,'H3C NX54 station table')
  local bymac={}
  out.partial=true
  if type(rows)~='table' or #rows>1024 then return out end
  for _,r in ipairs(rows) do
   if type(r)=='table' then
    local mac=C.mac(r[4])
    local band,ch=(C.text(r[6],12) or ''):match('^(%d%.?%d*G)%-(%d+)$')
    ch=tonumber(ch)
    if mac and ch and ch>=1 and ((band=='2.4G' and ch<=14) or (band=='5G' and ch>=32 and ch<=196)) then
     local name=C.text(r[2])
     if name and (name=='未知' or name:find('%.%.%.') or C.mac(name)==mac) then name=nil end
     local client=C.row(mac,true,nil,ip(r[3]),name,out.source,{
      ssid=C.text(r[5],32),band=band,channel=ch,rssi_raw=number(r[7],255),link_mbps=number(r[8],100000)})
     if not bymac[mac] then out.clients[#out.clients+1]=client;bymac[mac]=true end
    end
   end
  end
  -- A single page cannot establish absence or identify the serving Mesh node.
  out.valid=#out.clients>0
  return out
 end
end
