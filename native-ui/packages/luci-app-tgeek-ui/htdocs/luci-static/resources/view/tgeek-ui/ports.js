'use strict';
'require view';
'require view.tgeek.dashboard as dashboard';
return view.extend({handleSave:null,handleSaveApply:null,handleReset:null,load:function(){return dashboard.load()},render:function(data){return E('div',{class:'tgeek-ui-monitor tgeek-monitor-ports'},[E('h2',{},'物理端口'),dashboard.render(data,'ports')])}});
