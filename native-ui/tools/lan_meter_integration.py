"""Attach boot-period totals only to terminal data. Keep legacy speed sampling."""
def attach(root):
    reader=root/'usr/libexec/tgeek-panel-rates'
    js=root/'www/luci-static/resources/tgeek/panel.js'
    def patch(file, edits):
        data=file.read_text()
        for old,new in edits:
            if data.count(old)!=1:
                raise RuntimeError(f'Unexpected traffic source: {old}')
            data=data.replace(old,new)
        file.write_text(data)
    anchor='    [ "$switch_scope" -eq 1 ] || return 0'
    patch(reader,[(anchor,anchor+r"""
    if [ -s /var/run/tgeek-lan-bytes/snapshot ]; then
        cat /var/run/tgeek-lan-bytes/snapshot || :
    fi""")])
    anchor='function lanDevices(output, flowState, stale) {'
    patch(js,[
        ("        ['TGEEK_BRIDGE_'],","        ['TGEEK_LAN_METER', 'TGEEK_LAN_BYTES'],\n        ['TGEEK_BRIDGE_'],"),
        (anchor,r"""function terminalMeter(output) {
    const header = output.match(/^TGEEK_LAN_METER\t(\d+)\t(\d+)\t([01])$/m);
    if (!header) return null;
    const totals = new Map();
    for (const row of output.split('\n')) {
        if (!row.startsWith('TGEEK_LAN_BYTES\t')) continue;
        const [, mac, rx, tx] = row.split('\t');
        if (/^[a-f0-9]{2}(:[a-f0-9]{2}){5}$/.test(mac) && /^\d+$/.test(rx) && /^\d+$/.test(tx))
            totals.set(mac, [counterBytes(rx), counterBytes(tx)]);
    }
    if (totals.size !== Number(header[2])) return null;
    return { totals, source: 'IPv4 + IPv6 · ' + new Date(Number(header[1])*1000).toLocaleString() + ' 起' +
        (header[3]==='1' ? ' · 容量已满' : '') };
}
"""+anchor+"""
    const meter = terminalMeter(output);"""),
        ('const total = counters.get(device.mac) || flowState.counters.get(device.mac);',
         'const total = meter ? meter.totals.get(device.mac) : counters.get(device.mac) || flowState.counters.get(device.mac);'),
        ("totalSource:total?counterSources.get(device.mac)||'累计计数':''", "totalSource:total?(meter ? meter.source : counterSources.get(device.mac)||'累计计数'):''")
    ])
