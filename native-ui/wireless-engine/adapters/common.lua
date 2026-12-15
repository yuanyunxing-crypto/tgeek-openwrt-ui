local M={}
function M.obj(v)return type(v)=='table'and v or {}end
function M.text(v,n)if type(v)~='string'then return nil end;v=v:gsub('[%z\1-\31\127]',' ');if #v>(n or 96)then return nil end;return v end
function M.mac(v)
 if type(v)~='string'then return nil end
 v=v:lower():gsub('[:%.%-]','')
 if #v~=12 or v:find('[^%x]')or v=='000000000000'or tonumber(v:sub(1,2),16)%2==1 then return nil end
 return (v:gsub('(%x%x)','%1:')):sub(1,-2)
end
function M.ip(v)if type(v)=='string'and #v<=45 and v:match('^[%x%.:]+$')then return v end end
function M.bool(v)
 if v==true or v==1 or v=='1'or v=='true'or v=='yes'or v=='online'or v=='up'then return true end
 if v==false or v==0 or v=='0'or v=='false'or v=='no'or v=='offline'or v=='down'then return false end
end
function M.medium(v)
 if type(v)=='boolean'then return v and 'wireless'or 'wired'end
 if type(v)~='string'then return nil end
 local x=v:lower():gsub('[%s_%-]','')
 if x=='wireless'or x=='wifi'or x=='wlan'or x=='2g'or x=='2.4g'or x=='5g'or x=='6g'or x:find('802%.11')then return 'wireless'end
 if x=='wired'or x=='ethernet'or x=='lan'or x:find('802%.3')then return 'wired'end
end
function M.base(at,source)return {at=at,source=source,valid=false,authoritative=false,partial=false,clients={},disconnects={}}end
function M.row(mac,wireless,parent,address,name,source,extra)
 local r={mac=M.mac(mac),wireless=wireless,parent=parent,address=M.ip(address),name=M.text(name),source=source}
 for k,v in pairs(extra or {})do r[k]=v end
 return r
end
return M
