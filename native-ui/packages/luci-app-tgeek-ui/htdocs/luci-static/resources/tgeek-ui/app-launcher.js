'use strict';
'require baseclass';
// Only the already-authorized native dispatcher menu is used. No package scan.
const categories=[
 ['proxy','代理与 DNS',/nikki|mihomo|clash|passwall|openclash|mosdns|dnsmasq|smartdns|adguard|dnscrypt|ssrplus|shadowsocks|sing.box|homeproxy|代理|分流|域名解析/i],
 ['security','安全与访问控制',/firewall|fail2ban|oaf|appfilter|access.control|adblock|banip|防火墙|过滤|访问控制/i],
 ['network','网络与远程连接',/ddns|wireguard|tailscale|zerotier|openvpn|ipsec|frp|mwan|vpn|upnp|nps|samba|动态域名|远程|多线/i],
 ['container','容器与虚拟化',/docker|dockerman|podman|container|pve|virtual|容器|虚拟化/i],
 ['system','系统与运维',/watchdog|guard|monitor|statistics|ttyd|terminal|backup|wol|wake|守护|监控|终端|备份|唤醒/i],
 ['storage','存储与共享',/nas|nfs|dlna|aria2|transmission|qbit|cups|printer|filebrowser|存储|打印|下载|共享/i]
];
function category(node){const s=node.name+' '+node.title;return (categories.find(c=>c[2].test(s))||['other','其他应用'])[0]}
function collect(tree,children){
 const admin=children(tree).find(n=>n.name==='admin');if(!admin)return [];
 const result=[],seen=new Set();
 for(const group of children(admin)){
  if(!['services','vpn','nas','docker','containers'].includes(group.name))continue;
  const items=children(group);
  for(const node of items.length?items:[group]){
   if(!node||!node.name||!node.title||node.name==='tgeek-launcher')continue;
   const path=items.length?['admin',group.name,node.name]:['admin',group.name];
   const key=path.join('/');
   if(seen.has(key))continue;seen.add(key);
   result.push({key,path,title:node.title,category:category(node)});
  }
 }
 return result;
}
return baseclass.extend({categories:categories.map(c=>[c[0],c[1]]).concat([['other','其他应用']]),collect:collect});
