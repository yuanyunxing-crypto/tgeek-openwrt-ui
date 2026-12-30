"""Narrow topology fixes applied to the verified packaged panel source."""
from pathlib import Path


def replace_once(path, old, new):
    text = path.read_text()
    if text.count(old) != 1:
        raise ValueError(f"topology boundary anchor changed: {path}: {old[:80]}")
    path.write_text(text.replace(old, new, 1))


def attach_access(root):
    path = root / 'usr/share/tgeek-panel/topology-access.lua'
    old = "if safe and not accept then\n     n.parent=saved;n.link='remembered'"
    new = "if safe and port.state~='down' and not accept then\n     n.parent=saved;n.link='remembered'"
    replace_once(path, old, new)
    old = "local accept=current and (not saved or (ct>=at and current==saved) or (ct>at and (ck~='inferred' or kind=='inferred')))"
    new = "local accept=current and (not saved or (ct>=at and current==saved) or ct>at)"
    replace_once(path, old, new)


def attach_ui(root):
    path = root / 'www/luci-static/resources/tgeek/topology.js'
    old = "  const port=parent?.kind==='switch_port'?parent:edgePort||\n"
    new = """  // A current FDB-located AP may be nested under a shared downstream
  // group. Only accept the group's port when the AP itself reports that
  // same switch port; terminal MACs alone do not prove its parent.
  const sharedPort=parent?.kind==='group'&&parent.info?.shared_downstream&&n.link==='learned'
   ?nodes.find(candidate=>candidate.id===parent.parent&&candidate.kind==='switch_port'&&candidate.id===n.info.switch_port):null;
  const port=parent?.kind==='switch_port'?parent:sharedPort||edgePort||
"""
    replace_once(path, old, new)
