'use strict';
'require view';
'require view.tgeek.dashboard as dashboard';
return view.extend({handleSave:null,handleSaveApply:null,handleReset:null,load:function(){return dashboard.load()},render:function(data){return E('div',{class:'tgeek-ui-monitor tgeek-monitor-ports'},[E('h2',{},'物理端口与流量'),E('p',{class:'tgeek-port-scope'},'网卡硬件、链路协商及网络实时流量集中展示。WAN/PPPoE 等逻辑接口统计与物理网卡分别标识，不重复累计。'),dashboard.render(data,'ports')])}});
