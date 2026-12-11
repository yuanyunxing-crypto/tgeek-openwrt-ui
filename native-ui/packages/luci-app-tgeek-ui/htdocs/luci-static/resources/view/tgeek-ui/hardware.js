'use strict';
'require view';
'require view.tgeek.dashboard as dashboard';
return view.extend({handleSave:null,handleSaveApply:null,handleReset:null,load:function(){return dashboard.load()},render:function(data){return E('div',{class:'tgeek-ui-monitor tgeek-monitor-hardware'},[E('h2',{},'硬件监控'),dashboard.render(data,'hardware')])}});
