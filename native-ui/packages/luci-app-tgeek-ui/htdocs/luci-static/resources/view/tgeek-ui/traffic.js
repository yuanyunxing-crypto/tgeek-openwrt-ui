'use strict';
'require view';
'require view.tgeek.dashboard as dashboard';
return view.extend({handleSave:null,handleSaveApply:null,handleReset:null,load:function(){return dashboard.load()},render:function(data){return E('div',{class:'tgeek-ui-monitor tgeek-monitor-traffic'},[E('h2',{},'网络流量'),dashboard.render(data,'traffic')])}});
