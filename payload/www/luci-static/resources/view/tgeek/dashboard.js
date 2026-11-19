'use strict';
'require view';
'require fs';
'require poll';
'require ui';
'require rpc';

// Reuse MosDNS LuCI's own statistics API. Never scrape or fabricate metrics.
var callMosStats = rpc.declare({object: 'luci.mosdns', method: 'get_stats', expect: { '': {} }});
function readMosStats() {
    return callMosStats().catch(function() { return null; });
}


function cell(t, cls) { return E('td', { 'class': cls || '' }, String(t == null ? '—' : t)); }
function text(t) { return t == null || t === '' ? '—' : String(t); }
function formatBytes(v, rate) {
    if (v == null || !isFinite(v) || v < 0) return '—';
    var u = ['B','KB','MB','GB','TB']; var n = Number(v), i = 0;
    while (n >= 1024 && i < u.length-1) { n /= 1024; i++; }
    return n.toFixed(i === 0 ? 0 : 2) + ' ' + u[i] + (rate ? '/s' : '');
}
function readData() {
    return fs.exec('/usr/libexec/tgeek-ui-read', ['status']).then(function(r) {
        if (r.code !== 0) throw new Error(r.stderr || '数据采集失败');
        return JSON.parse(r.stdout || '{}');
    });
}
function readProviderNodes(){
    function exec(args){
        return fs.exec('/usr/libexec/tgeek-ui-read',args).then(function(result){
            if(result.code!==0) throw new Error(result.stderr||'无法读取订阅节点');
            return result.stdout;
        });
    }
    return exec(['provider-open']).then(function(output){
        var snapshot=JSON.parse(output), pageSize=24576;
        if(!Number.isInteger(snapshot.bytes)||snapshot.bytes<1||snapshot.bytes>8388608||
           !/^[a-zA-Z0-9]{8}$/.test(snapshot.token)) throw new Error('订阅快照无效');
        var data=new Uint8Array(snapshot.bytes), offset=0, page=0;
        function next(){
            if(offset===data.length){
                var decoded=JSON.parse(new TextDecoder('utf-8').decode(data));
                if(!decoded.providers||typeof decoded.providers!=='object') throw new Error('订阅节点格式异常');
                return decoded.providers;
            }
            return exec(['provider-page',snapshot.token,String(page++)]).then(function(encoded){
                var bytes=atob(encoded);
                if(bytes.length!==Math.min(pageSize,data.length-offset)) throw new Error('订阅数据读取不完整');
                for(var i=0;i<bytes.length;i++) data[offset+i]=bytes.charCodeAt(i);
                offset+=bytes.length;
                return next();
            });
        }
        return Promise.resolve().then(next).finally(function(){
            return exec(['provider-close',snapshot.token]).catch(function(){});
        });
    });
}
function action(args) {
    return fs.exec('/usr/libexec/tgeek-ui-switch', args).then(function(r) {
        if (r.code !== 0) throw new Error(r.stderr || '操作失败');
        return r;
    });
}
function deviceAction(mac, mode) {
    return fs.exec('/usr/libexec/tgeek-ui-device', [mac, mode]).then(function(r) {
        if (r.code !== 0) throw new Error(r.stderr || r.stdout || '操作失败');
        return r;
    });
}
return view.extend({
    handleSave: null, handleSaveApply: null, handleReset: null,
    load: function() { return readData(); },
    render: function(data) {
        var self=this; this.last=null; this.rate={}; this.busy=false; this.info=data;
        this.providerRefreshAt=0;
        this.providerLoading=false;
        this.providerNodes={};
        this.lanSample=null; this.lanDevices=[];
        this.root=E('div',{'class':'tgeek-ui'});this.policyDirty=false;this.groupPending={};this.currentGroups={};this.hist=[];this.corePrevious={};
        this.root.appendChild(E('link', { rel:'stylesheet', href: L.resource('tgeek-ui.css') }));
        var statitems=[['CPU 温度','temp'],['CPU 使用率','cpu'],['内存占用','mem']];
        this.root.appendChild(E('section',{'class':'tg-panel tg-hardware'},[
            E('div',{'class':'tg-title'},E('h3',{},'系统 / 硬件信息')),
            E('div',{'class':'tg-hwgrid'},[['硬件型号','model'],['系统版本','release'],['内核版本','kernel'],['系统架构','architecture'],['系统负载','load'],['主机名称','hostname']].map(function(a){return E('div',{},[E('span',{},a[0]),E('b',{id:'tg-hw-'+a[1]},'—')]);}))
        ]));
        var statCards=statitems.map(function(a){
            return E('div',{'class':'tg-stat'},[E('label',{},a[0]),E('strong',{id:'tg-'+a[1]},'—')]);
        });
        statCards.push(E('div',{'class':'tg-stat'},[
            E('span',{'class':'tg-faint'},'硬盘与 NVMe 温度'),
            E('div',{'class':'tg-disk-readings',id:'tg-disks'},'—')
        ]));
        this.root.appendChild(E('div',{'class':'tg-grid'},statCards));
        this.root.appendChild(E('section',{'class':'tg-panel tg-cpudetail'},[
            E('div',{'class':'tg-title'},[E('h3',{},'CPU 核心与温度'),E('span',{'class':'tg-faint',id:'tg-temperature-source'},'—')]),
            E('div',{'class':'tg-core-list',id:'tg-cores'},'—'),
            E('div',{'class':'tg-temp-history',id:'tg-temp-history'},'—'),
            E('div',{'class':'tg-uptime'},[
                E('span',{'class':'tg-faint'},'运行时间'),
                E('b',{id:'tg-uptime'},'—')
            ])
        ]));
        this.groups=E('div',{'class':'tg-appgrid'});
        this.groupSearch=E('input',{type:'search',placeholder:'搜索策略组 / 应用',input:function(){self.filterGroups();}});
        this.groupChanged=E('input',{type:'checkbox',change:function(){self.filterGroups();}});
        var nikki=E('section',{'class':'tg-panel'},[
            E('div',{'class':'tg-title'},[E('h3',{},'Nikki'),E('span',{'class':'tg-state',id:'tg-nikki-state'},'—')]),
            E('div',{'class':'tg-device'},[
                E('label',{},'设备'),
                E('select',{id:'tg-device-select','aria-label':'局域网设备',change:function(){self.policyDirty=false;self.syncDevicePolicy();}},[E('option',{value:''},'—')]),
                E('label',{},'设备代理模式'),
                E('select',{id:'tg-device-policy','aria-label':'设备代理模式',change:function(){self.policyDirty=true;}},[E('option',{value:'on'},'使用代理 + DNS'),E('option',{value:'off'},'不使用代理 / DNS 接管')]),
                E('button',{type:'button',click:function(){self.applyDevice();}},'应用设备设置')
            ]),
            E('div',{'class':'tg-filter'},[this.groupSearch,E('label',{},[this.groupChanged,' 仅显示已修改'])]),
            E('div',{'class':'tg-scroll'},this.groups),
            E('div',{'class':'tg-actions'},[
                E('span',{'class':'tg-faint',id:'tg-dirty'},'未修改'),
                E('button',{type:'button',click:function(){self.applyGroups();}},'应用节点更改'),
                E('button',{type:'button',click:function(){self.groupPending={};self.updateGroups();}},'取消修改'),
                E('button',{type:'button',click:function(){self.refresh();return self.syncProviderHistory(true);}},'刷新节点')
            ]),
            E('div',{'class':'tg-msg',id:'tg-switch-msg'},''),
            E('div',{'class':'tg-msg',id:'tg-provider-msg',role:'status'},'')
        ]);
        var mos=E('section',{'class':'tg-panel'},[
            E('div',{'class':'tg-title'},[E('h3',{},'MosDNS'),E('span',{'class':'tg-state',id:'tg-mos-state'},'—')]),
            E('div',{'class':'tg-mini tg-mos-stats'},[['DNS 请求','mos-count'],['平均响应','mos-avg'],['拦截率','mos-block'],['已拦截','mos-block-count'],['缓存命中','mos-cache'],['实时 QPS','mos-qps']].map(function(a){return E('div',{},[E('strong',{id:'tg-'+a[1]},'—'),E('span',{},a[0])]);}))
        ]);
        var traffic=E('section',{'class':'tg-panel'},[
            E('div',{'class':'tg-title'},[E('h3',{},'网络流量'),E('span',{'class':'tg-faint'},'WAN / WAN2')]),
            E('div',{'class':'tg-flows'},[E('div',{},[E('span',{'class':'tg-faint'},'↓ 下载'),E('strong',{id:'tg-traffic-down'},'—')]),E('div',{},[E('span',{'class':'tg-faint'},'↑ 上传'),E('strong',{id:'tg-traffic-up'},'—')])]),
            E('div',{'class':'tg-inline'},[E('span',{'class':'tg-faint'},'累计接收'),E('b',{id:'tg-total-down'},'—'),E('span',{'class':'tg-faint'},'累计发送'),E('b',{id:'tg-total-up'},'—')])
        ]);
        this.root.appendChild(E('div',{'class':'tg-main'},[nikki]));
        this.root.appendChild(E('div',{'class':'tg-secondary'},[mos]));
        this.ifacebox=E('div',{'class':'tg-ifaces'});
        this.portcards=E('div',{'class':'tg-physical-grid'});
        var ports=E('div',{'class':'tg-port-info'},[
            E('div',{'class':'tg-title'},E('h3',{},'物理网口 · 链路协商')),
            this.portcards
        ]);
        this.root.appendChild(E('section',{'class':'tg-panel tg-under tg-network-panel'},[
            E('div',{'class':'tg-network-layout'},[
                E('div',{'class':'tg-network-left'},[traffic,this.ifacebox]),
                ports
            ])
        ]));
        this.leasebody=E('tbody');this.search=E('input',{type:'search',placeholder:'搜索设备 / IP / MAC',input:function(){self.updateLeases();}});
        this.filter=E('select',{change:function(){self.updateLeases();}},[E('option',{value:'all'},'全部'),E('option',{value:'online'},'在线'),E('option',{value:'unknown'},'未确认')]);
        this.root.appendChild(E('section',{'class':'tg-panel tg-under'},[
            E('div',{'class':'tg-title'},[E('div',{'class':'tg-inline'},[E('h3',{},'局域网设备与 DHCP 租约'),
                E('span',{'class':'tg-state',id:'tg-lan-count'},'在线 — / 设备总数 —')]),E('div',{'class':'tg-tools'},[
                this.search,this.filter,
                E('button',{type:'button',id:'tg-lan-scan',click:function(){return self.scanLan();}},'扫描在线设备')
            ])]),
            E('div',{'class':'tg-msg',id:'tg-lan-scan-msg',role:'status'},''),
            E('div',{'class':'tg-msg',id:'tg-lan-coverage'},''),
            E('div',{'class':'tg-tablewrap'},E('table',{},[E('thead',{},E('tr',{},['设备名称','IP 地址','MAC','状态','实时下载','实时上传','租约剩余'].map(function(t){return E('th',{},t);}))),this.leasebody]))
        ]));
        this.root.appendChild(E('div',{'class':'tg-footer'},'TGEEK 技术支持 · wx:oldboy_jamin'));
        this.applyData(data);
        readMosStats().then(function(stats){self.updateMosStats(stats);});
        this.syncProviderHistory(false);
        poll.add(function(){
            self.syncProviderHistory(false);
            return self.refresh();
        },5);
        return this.root;
    },
    get: function(id){return this.root.querySelector('#tg-'+id);},
    put: function(id,v){var e=this.get(id);if(e)e.textContent=text(v);},
    refresh: function(){var self=this;if(this.busy)return Promise.resolve();this.busy=true;return Promise.all([readData(),readMosStats()]).then(function(items){self.applyData(items[0]);self.updateMosStats(items[1]);}).catch(function(e){ui.addNotification(null,E('p',{},'TGEEK 数据读取失败'),'danger');}).then(function(){self.busy=false;});},
    updateMosStats: function(s){
        // Values match the official luci.mosdns.get_stats response schema.
        // API unavailable -> no data; 0 remains a valid real measurement.
        var valid=s && typeof s==='object' && !s.error;
        var num=function(k){return valid && s[k]!=null && s[k]!=='' && isFinite(Number(s[k])) ? Number(s[k]) : null;};
        var total=num('total_queries'), avg=num('avg_latency_ms'), bp=num('blocked_percentage');
        var blocked=num('blocked_queries'), cached=num('cached_queries'), qps=num('qps');
        this.put('mos-count',total==null?'—':total.toLocaleString());
        this.put('mos-avg',avg==null?'—':avg.toFixed(1)+' ms');
        this.put('mos-block',bp==null?(total>0&&blocked!=null?(100*blocked/total).toFixed(2)+'%':'—'):bp.toFixed(2)+'%');
        this.put('mos-block-count',blocked==null?'—':blocked.toLocaleString());
        this.put('mos-cache',cached==null?'—':cached.toLocaleString());
        this.put('mos-qps',qps==null?'—':qps.toFixed(1));
    },
    applyData: function(d){
        var self=this, now=Date.now(), prior=this.last, dt=prior?(now-prior.t)/1000:0;
        ['model','release','kernel','architecture','load','hostname'].forEach(function(k){self.put('hw-'+k,d[k]);});
        var temp=d.temperature||{};
        this.put('temp',temp.cpu_temp==null?'—':Number(temp.cpu_temp).toFixed(1)+'°C');
        this.put('temperature-source',temp.source==='local'?'本机 CPU':(temp.source==='pve'?'PVE 宿主机 CPU':'—'));
        if (temp.cpu_temp!=null && isFinite(Number(temp.cpu_temp))) {
            this.hist.push(Number(temp.cpu_temp));
            if(this.hist.length>48) this.hist.shift();
        } else this.hist=[];
        this.renderTemperature(temp);
        var disks=Array.isArray(temp.disks)?temp.disks.filter(function(disk){
            return disk&&Number.isFinite(disk.temp);
        }).map(function(disk){
            return E('div',{},[E('span',{title:disk.type+' · '+disk.name},disk.type+' · '+disk.name),E('b',{},disk.temp.toFixed(1)+'°C')]);
        }):[];
        var diskPanel=this.get('disks');
        diskPanel.replaceChildren.apply(diskPanel,disks.length?disks:[
            E('span',{'class':'tg-faint'},'暂无可读的磁盘温度')
        ]);
        this.renderCores(d.cpu_cores||[],temp);
        if (prior && d.cpu_total>prior.cpu_total && dt>0) {
            var used=(d.cpu_total-prior.cpu_total)-(d.cpu_idle-prior.cpu_idle);
            this.put('cpu',Math.max(0,Math.min(100,100*used/(d.cpu_total-prior.cpu_total))).toFixed(1)+'%');
        }
        if (d.mem_total_kb>0) this.put('mem',(100*(d.mem_total_kb-d.mem_available_kb)/d.mem_total_kb).toFixed(1)+'%');
        this.put('uptime',Math.floor((d.uptime||0)/86400)+'天 '+Math.floor((d.uptime||0)%86400/3600)+'小时');
        var interfaces=d.interfaces||[], rx=0,tx=0,dr=0,ur=0;
        for(var i=0;i<interfaces.length;i++){
            var a=interfaces[i], key=a.name, old=this.rate[key];
            if(key==='wan'||key==='wan2') {rx+=a.rx||0;tx+=a.tx||0;
                if(old && old.device===a.device && dt>0 && a.rx>=old.rx && a.tx>=old.tx){dr+=(a.rx-old.rx)/dt;ur+=(a.tx-old.tx)/dt;}
            }
            this.rate[key]={rx:a.rx,tx:a.tx,device:a.device};
        }
        this.put('traffic-down',prior?formatBytes(dr,true):'—');this.put('traffic-up',prior?formatBytes(ur,true):'—');
        this.put('total-down',formatBytes(rx));this.put('total-up',formatBytes(tx));
        this.last={t:now,cpu_total:d.cpu_total,cpu_idle:d.cpu_idle};this.info=d;
        this.put('nikki-state',d.nikki && d.nikki.running?'运行中':'未运行');
        this.put('mos-state',d.mosdns && d.mosdns.running?'运行中':'未运行');
        // MosDNS statistics are rendered by updateMosStats() from luci.mosdns.get_stats.
        this.updateInterfaces();this.updatePhysicalPorts();this.updateLan(d.lan);this.updateLeases();this.updateGroups();
    },
    updateInterfaces: function(){var arr=this.info.interfaces||[], out=[];
        arr.forEach(function(a){out.push(E('div',{'class':'tg-iface'},[
            E('div',{'class':'tg-inline'},[E('strong',{},a.name.toUpperCase()+' · '+a.device),E('span',{'class':'tg-faint'},a.up?'已连接':'未连接')]),
            E('div',{'class':'tg-iface-grid'},[
                E('div',{},[E('span',{},'IPv4 地址'),E('b',{},text(a.ipv4))]),
                E('div',{},[E('span',{},'链路速率'),E('b',{},a.speed_mbps>0?a.speed_mbps+' Mbps':'—')]),
                E('div',{},[E('span',{},'累计接收'),E('b',{},formatBytes(a.rx))]),
                E('div',{},[E('span',{},'累计发送'),E('b',{},formatBytes(a.tx))])
            ])
        ]));});
        this.ifacebox.replaceChildren.apply(this.ifacebox,out.length?out:[E('span',{'class':'tg-faint'},'—')]);
    },
    updatePhysicalPorts: function(){
        var ports=this.info.physical_ports||[];
        var cards=ports.map(function(p){
            var linked=p.carrier===true;
            return E('div',{'class':'tg-physical-card'},[
                E('div',{'class':'tg-physical-header'},[
                    E('strong',{},text(p.name)),
                    E('span',{'class':linked?'tg-link-up':'tg-link-down'},linked?'已连接':'未连接')
                ]),
                E('div',{'class':'tg-physical-meta'},[
                    E('div',{},[E('span',{},'协商速率'),E('b',{},linked&&Number(p.speed_mbps)>0?p.speed_mbps+' Mbps':'—')]),
                    E('div',{},[E('span',{},'双工'),E('b',{},linked?(p.duplex==='full'?'全双工':p.duplex==='half'?'半双工':'—'):'—')]),
                    E('div',{},[E('span',{},'累计接收 RX'),E('b',{},p.rx==null?'—':formatBytes(p.rx))]),
                    E('div',{},[E('span',{},'累计发送 TX'),E('b',{},p.tx==null?'—':formatBytes(p.tx))])
                ])
            ]);
        });
        this.portcards.replaceChildren.apply(this.portcards,cards.length?cards:[E('span',{'class':'tg-faint'},'—')]);
    },
    updateLan: function(lan){
        var previous=this.lanSample, devices=new Map(), addresses=new Map();
        var elapsed=previous&&lan&&lan.ready?lan.sample-previous.time:0;
        ((lan&&lan.addresses)||[]).forEach(function(address){
            var device=devices.get(address.mac);
            if(!device){
                device={mac:address.mac,ips:[],host:'',expires:null,online:false,rx:null,tx:null};
                devices.set(address.mac,device);
            }
            device.ips.push(address.ip);
            if(address.host) device.host=address.host;
            if(address.expires!=null) device.expires=address.expires;
            if(address.reachable) device.online=true;
            addresses.set(address.ip,address);
            var old=elapsed>0&&previous.addresses.get(address.ip);
            if(!old||old.mac!==address.mac) return;
            ['rx','tx'].forEach(function(direction){
                var delta=address[direction]-old[direction];
                if(delta<0) return;
                device[direction]=(device[direction]||0)+delta/elapsed;
                if(delta>0) device.online=true;
            });
        });
        this.lanSample=lan&&lan.ready?{time:lan.sample,addresses:addresses}:null;
        this.lanDevices=Array.from(devices.values());
        this.lanDevices.forEach(function(device){
            device.ips.sort(function(a,b){return Number(a.includes(':'))-Number(b.includes(':'))||a.localeCompare(b);});
        });
        this.lanDevices.sort(function(a,b){
            return Number(b.online)-Number(a.online)||(a.host||a.ips[0]).localeCompare(b.host||b.ips[0]);
        });
        var onlineCount=this.lanDevices.filter(function(device){return device.online;}).length;
        this.put('lan-count',lan?'在线 '+onlineCount+' 台 / 设备总数 '+this.lanDevices.length+' 台':'在线 — / 设备总数 —');
        var note='速率统计经过 OpenWrt 的 IPv4 / IPv6 流量。同网段交换机内转发的流量需从交换机或设备端采集。';
        if(!lan||!lan.ready) note='LAN 流量计数暂不可用。 '+note;
        else if(lan.offload) note='已启用流量分载，部分流量可能绕过计数。 '+note;
        this.put('lan-coverage',note);
    },
    scanLan: function(){
        var self=this, button=this.get('lan-scan'), msg=this.get('lan-scan-msg');
        if(button.disabled) return;
        button.disabled=true;
        msg.textContent='正在扫描 LAN IPv4 设备…';
        return fs.exec('/usr/libexec/tgeek-ui-lan',['scan']).then(function(result){
            if(result.code!==0) throw new Error(result.stderr||'扫描失败');
            return self.refresh();
        }).then(function(){
            msg.textContent='扫描完成，设备列表会随采样刷新';
        }).catch(function(error){
            msg.textContent='扫描失败 · '+String(error.message||error).trim();
        }).finally(function(){
            button.disabled=false;
        });
    },
    updateLeases: function(){
        var data=this.lanDevices, q=(this.search.value||'').toLowerCase(), f=this.filter.value||'all';
        var sel=this.get('device-select'), last=sel.value;
        var entries=data.map(function(device){
            return E('option',{value:device.mac},(device.host||device.mac)+' · '+device.ips[0]);
        });
        sel.replaceChildren.apply(sel,entries.length?entries:[E('option',{value:''},'暂无设备')]);
        if(data.some(function(device){return device.mac===last;})) sel.value=last;
        else this.policyDirty=false;
        if(!this.policyDirty) this.syncDevicePolicy();
        var now=Math.floor(Date.now()/1000);
        var rows=data.filter(function(device){
            var state=device.online?'online':'unknown';
            return (f==='all'||state===f)&&[device.host,device.mac].concat(device.ips).join(' ').toLowerCase().includes(q);
        }).map(function(device){
            var expiry=device.expires==null?'—':device.expires===0?'永久':
                device.expires<now?'已过期':Math.floor((device.expires-now)/60)+'分钟';
            var ipCell=cell(device.ips[0]+(device.ips.length>1?' +'+(device.ips.length-1):''));
            ipCell.title=device.ips.join('\n');
            return E('tr',{},[
                cell(device.host||'—'),ipCell,cell(device.mac),cell(device.online?'在线':'未确认'),
                cell(formatBytes(device.rx,true)),cell(formatBytes(device.tx,true)),cell(expiry)
            ]);
        });
        this.leasebody.replaceChildren.apply(this.leasebody,rows.length?rows:[
            E('tr',{},E('td',{colspan:7},data.length?'没有符合条件的设备':'暂未发现设备'))
        ]);
    },
    filterGroups: function(){
        var q=(this.groupSearch.value||'').toLowerCase(), only=this.groupChanged.checked;
        this.groups.querySelectorAll('.tg-app').forEach(function(el){
            var name=el.getAttribute('data-name')||'';
            var changed=el.getAttribute('data-dirty')==='1';
            el.style.display=(name.toLowerCase().includes(q)&&(!only||changed))?'':'none';
        });
    },
    proxyHealth: function(proxies, name, testUrl){
        var selected=name, seen=new Set(), proxy=proxies[name];
        while(proxy&&Array.isArray(proxy.all)){
            if(seen.has(name)) return '出口未解析';
            seen.add(name);
            testUrl=proxy.testUrl||testUrl;
            name=proxy.fixed||proxy.now;
            if(!name) return Array.isArray(proxy.all)&&proxy.type==='LoadBalance'?'按连接分配':'出口未解析';
            proxy=proxies[name];
        }
        var prefix=name&&name!==selected?name+' · ':'';
        if(!proxy) return prefix+'未测速';
        if(proxy.type==='Direct') return prefix+'直连';
        if(proxy.type==='Reject'||proxy.type==='RejectDrop') return prefix+'拒绝';
        function latest(state){
            var history=state&&state.history;
            return Array.isArray(history)&&history.length?history[history.length-1]:null;
        }
        var extra=proxy.extra||{};
        var sample=latest(extra[testUrl]);
        if(!sample){
            sample=latest(proxy);
            Object.keys(extra).forEach(function(url){
                var candidate=latest(extra[url]);
                if(candidate&&(!sample||Date.parse(candidate.time)>Date.parse(sample.time))) sample=candidate;
            });
        }
        if(!sample) return prefix+'无测速记录';
        if(sample.delay===0) return prefix+'测速失败';
        return prefix+(Number.isFinite(sample.delay)&&sample.delay>0?sample.delay+' ms':'未测速');
    },
    updateGroups: function(){
        var self=this, groups=this.proxyInventory(), arr=[];
        var scroll=this.groups.parentNode;
        var scrollTop=scroll?scroll.scrollTop:0;
        Object.keys(groups).forEach(function(name){var g=groups[name];if(g && ['Selector','URLTest','Fallback'].includes(g.type)&&Array.isArray(g.all))arr.push({name:name,group:g});});
        arr.sort(function(a,b){return (a.group.type==='Selector'?0:1)-(b.group.type==='Selector'?0:1)||a.name.localeCompare(b.name);});
        this.currentGroups={};
        this.groups.replaceChildren.apply(this.groups,arr.map(function(item){
            var g=item.group, name=item.name, current=g.fixed||g.now||'', isAuto=(g.type==='URLTest'||g.type==='Fallback');
            var actual=(isAuto&&!g.fixed)?'__tgeek_auto__':current;
            self.currentGroups[name]=actual;
            var pending=Object.prototype.hasOwnProperty.call(self.groupPending,name)?self.groupPending[name]:actual;
            if(pending===actual) delete self.groupPending[name];
            var choices=[], health=new Map();
            function addChoice(value, label, nodeName){
                var status=self.proxyHealth(groups,nodeName,g.testUrl);
                health.set(value,status);
                choices.push(E('option',{value:value},label+' · '+status));
            }
            if(isAuto) addChoice('__tgeek_auto__','♻️ 自动 · '+text(g.now),g.now);
            g.all.forEach(function(n){addChoice(n,n,n);});
            var changed=pending!==actual;
            function statusLabel(value){
                var label=health.get(value)||'未测速';
                return (value===actual?'当前：':'待应用：')+label;
            }
            var status=E('small',{'class':'tg-node-health'},statusLabel(pending));
            var select=E('select',{'data-group':name,change:function(){
                var value=this.value;
                if(value===self.currentGroups[name]) delete self.groupPending[name];
                else self.groupPending[name]=value;
                status.textContent=statusLabel(value);
                self.updateDirty();
            }},choices);
            select.value=pending;
            var row=E('div',{'class':'tg-app','data-name':name,'data-dirty':changed?'1':'0'},[E('span',{title:name},name),select,status]);
            return row;
        }));
        if(!arr.length) this.groups.appendChild(E('span',{'class':'tg-faint'},'—'));
        this.updateDirty();
        if(scroll) scroll.scrollTop=scrollTop;
    },
    updateDirty: function(){
        var count=Object.keys(this.groupPending).length;
        this.put('dirty', count?('待应用 '+count+' 项'):'未修改');
        this.groups.querySelectorAll('select[data-group]').forEach(function(el){
            var row=el.parentNode, actual=this.currentGroups[el.getAttribute('data-group')];
            row.setAttribute('data-dirty',el.value===actual?'0':'1');
        }.bind(this));
        this.filterGroups();
    },
    proxyInventory: function(){
        var nikki=this.info.nikki||{};
        var groups=Object.assign(Object.create(null),(nikki.proxies||{}).proxies||{});
        var providers=this.providerNodes||{};
        Object.keys(providers).forEach(function(provider){
            var nodes=(providers[provider]||{}).proxies;
            if(!Array.isArray(nodes)) return;
            nodes.forEach(function(node){
                if(!node||!node.name) return;
                var existing=groups[node.name];
                if(!existing) groups[node.name]=node;
                else if(!Array.isArray(existing.all)){
                    groups[node.name]=Object.assign({},existing,{
                        history:existing.history&&existing.history.length?existing.history:node.history,
                        extra:Object.assign({},node.extra||{},existing.extra||{})
                    });
                }
            });
        });
        return groups;
    },
    syncProviderHistory: function(force){
        var self=this;
        if(this.providerLoading||(!force&&(!(this.info.nikki||{}).running||Date.now()-this.providerRefreshAt<30000))) return Promise.resolve();
        this.providerLoading=true;
        this.providerRefreshAt=Date.now();
        return readProviderNodes().then(function(nodes){
            self.providerNodes=nodes;
            self.updateGroups();
            self.put('provider-msg','延时来自 Nikki 已有测速记录');
        }).catch(function(){
            self.put('provider-msg','订阅延时暂无法同步');
        }).finally(function(){
            self.providerLoading=false;
        });
    },
    applyGroups: function(){
        var self=this, entries=Object.keys(this.groupPending).map(function(k){return [k,self.groupPending[k]];});
        if(!entries.length)return;
        if(!confirm('将依次修改 '+entries.length+' 个 Nikki 策略组，确定应用？'))return;
        var msg=this.get('switch-msg');msg.textContent='正在应用节点设置…';
        var failures=[], successes=0;
        var next=Promise.resolve();
        entries.forEach(function(entry){next=next.then(function(){
            var args=entry[1]==='__tgeek_auto__'?['auto',entry[0]]:['set',entry[0],entry[1]];
            return action(args).then(function(){successes++;}).catch(function(e){failures.push(entry[0]+': '+String(e.message||e));});
        });});
        return next.then(function(){return self.refresh();}).then(function(){
            entries.forEach(function(entry){if(self.currentGroups[entry[0]]===entry[1])delete self.groupPending[entry[0]];else if(!failures.some(function(x){return x.indexOf(entry[0]+': ')===0;}))failures.push(entry[0]+': 状态未确认');});
            self.updateDirty();
            msg.textContent='已确认 '+(entries.length-failures.length)+' 项'+(failures.length?'，失败：'+failures.join('；'):'');
        }).catch(function(e){msg.textContent='应用后读取失败：'+String(e.message||e);});
    },
    renderCores: function(list, temp){
        var out=[], old=this.corePrevious, newer={};
        // Per-core temperatures are supplied by the selected temperature source.
        // Never fabricate a temperature when the sensor exposes no core reading.
        var temps=(temp && Array.isArray(temp.cores)) ? temp.cores : [];
        list.forEach(function(c, i){
            var prev=old[c.name], delta=prev?c.total-prev.total:0, idle=prev?c.idle-prev.idle:0;
            newer[c.name]={total:c.total,idle:c.idle};
            var pct=delta>0?Math.max(0,Math.min(100,100*(delta-idle)/delta)):null;
            var num=Number(String(c.name).replace(/^cpu/,''));
            var idx=isFinite(num)&&num>=0?num:i;
            var degree=temps[idx];
            var valid=degree!=null && degree!=='' && isFinite(Number(degree)) && Number(degree)>=-20 && Number(degree)<=120;
            var coreName='Core '+idx;
            out.push(E('div',{'class':'tg-core'},[
                E('span',{'class':'tg-core-name'},coreName),
                E('div',{'class':'tg-corebar','aria-label':coreName+' CPU 使用率'},E('i',{style:'width:'+(pct==null?0:pct)+'%'})),
                E('b',{'class':'tg-core-percent'},pct==null?'—':pct.toFixed(0)+'%'),
                E('span',{'class':'tg-core-degree'},valid?Number(degree).toFixed(1)+'°C':'—')
            ]));
        });
        this.corePrevious=newer;
        var root=this.get('cores');root.replaceChildren.apply(root,out.length?out:[E('span',{},'—')]);
    },
    renderTemperature: function(temp){
        var root=this.get('temp-history');
        if (!root) return;
        var lo=this.hist.length?Math.min.apply(null,this.hist):null;
        var hi=this.hist.length?Math.max.apply(null,this.hist):null;
        var label=E('div',{'class':'tg-chart-top'},[
            E('span',{},'CPU 温度趋势'),
            E('span',{},lo==null?'—':'最低 '+lo.toFixed(1)+'°C · 最高 '+hi.toFixed(1)+'°C')
        ]);
        if (!this.hist.length) { root.replaceChildren(label,E('span',{'class':'tg-faint'},'暂无温度数据'));return; }
        // Canvas is a real browser element, not E('svg') (which may create an HTML namespace element).
        var canvas=document.createElement('canvas');
        canvas.width=800;canvas.height=96;canvas.className='tg-temperature-canvas';
        root.replaceChildren(label,canvas);
        var ctx=canvas.getContext('2d');
        if (!ctx) return;
        var w=800,h=96,pad=8;
        ctx.clearRect(0,0,w,h);
        ctx.strokeStyle='#deebe2';ctx.lineWidth=1;ctx.setLineDash([7,7]);
        [18,48,78].forEach(function(y){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(w,y);ctx.stroke();});
        ctx.setLineDash([]);
        var low=Math.floor(lo-1),high=Math.ceil(hi+1),span=Math.max(1,high-low);
        var pts=this.hist.map(function(v,i){return {x:pad+(w-2*pad)*(this.hist.length===1?0.5:i/(this.hist.length-1)),y:h-pad-(v-low)*(h-2*pad)/span};}.bind(this));
        ctx.strokeStyle='#20644f';ctx.lineWidth=3;ctx.lineJoin='round';ctx.lineCap='round';
        ctx.beginPath();pts.forEach(function(p,i){if(i===0)ctx.moveTo(p.x,p.y);else ctx.lineTo(p.x,p.y);});
        if(pts.length>1)ctx.stroke();
        if(pts.length===1){ctx.beginPath();ctx.arc(pts[0].x,pts[0].y,4,0,Math.PI*2);ctx.fillStyle='#20644f';ctx.fill();}
    },
    syncDevicePolicy: function() {
        if (this.policyDirty) return;
        var sel=this.get('device-select'), policy=this.get('device-policy');
        if (!sel || !policy || !sel.value) return;
        var list=(this.info.proxy_macs||[]).map(function(v){return String(v).toUpperCase();});
        policy.value=list.indexOf(String(sel.value).toUpperCase())>=0?'on':'off';
    },
    applyDevice: function() {
        var self=this, select=this.get('device-select'), policy=this.get('device-policy');
        var mac=select && select.value, mode=policy && policy.value;
        if (!mac || !/^([0-9a-fA-F]{2}:){5}[0-9a-fA-F]{2}$/.test(mac)) {
            ui.addNotification(null,E('p',{},'设备缺少有效 MAC 地址，无法设置'));return;
        }
        if (!confirm('将修改 Nikki 设备访问控制并重新加载 Nikki，可能短暂中断代理连接。确定继续？')) return;
        var btn=this.root.querySelector('.tg-device button'); if(btn) btn.disabled=true;
        deviceAction(mac, mode).then(function(r){
           ui.addNotification(null,E('p',{},'Nikki 配置已提交并重载，请测试设备实际网络行为'));
           self.policyDirty=false;return self.refresh();
        }).catch(function(e){ui.addNotification(null,E('p',{},'设备设置失败：'+String(e.message||e)),'danger');})
          .then(function(){if(btn) btn.disabled=false;});
    },
    changeGroup: function(name,val,original){var self=this;
        var msg=this.get('switch-msg');msg.textContent='提交中…';
        var args=val==='__tgeek_auto__'?['auto',name]:['set',name,val];
        action(args).then(function(){msg.textContent='已更新：'+name;return self.refresh();}).catch(function(err){msg.textContent='切换失败：'+String(err.message||err);self.refresh();});
    }
});
