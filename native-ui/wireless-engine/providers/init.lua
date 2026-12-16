local M={}
function M.new(root)
 local out={}
 local map={linksys='linksys',asus='asus',xiaomi='xiaomi',omada='omada',h3c='h3c',['h3c-magic']='h3c-magic',ruijie='ruijie'}
 for vendor,file in pairs(map)do out[vendor]=dofile(root..'/providers/'..file..'.lua')(root)end
 return out
end
return M
