'use strict';
'require view';
'require tgeek.topology as topology';
return view.extend({handleSave:null,handleSaveApply:null,handleReset:null,render:function(){return E('div',{class:'tgeek-ui-monitor'},[E('h2',{},'网络拓扑'),topology.render()])}});
