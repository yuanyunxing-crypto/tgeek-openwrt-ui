local M={}
function M.new(root)
 local out={}
 for _,vendor in ipairs({'auto','linksys','asus','xiaomi','omada','h3c','h3c-magic','ruijie'})do out[vendor]=dofile(root..'/providers/'..vendor..'.lua')(root)end
 return out
end
return M
