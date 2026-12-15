# TGEEK UI V1.3.0 development build

> Development preview only. Do not install on a production router before the target AP models have been verified. This is not a stable release and is not published to the release branch.

## Build contents
- OpenWrt 24.10: IPK theme and UI packages.
- OpenWrt 25.12: signed preview APK theme and UI packages.
- Embedded base: TGEEK Panel 1.9.66-r50.
- Includes the independent V1.3.0 wireless engine, daemon, transport providers, topology bridge and mode helper.
- The new wireless engine is installed but **disabled by default**. The legacy AP collector remains active.

## Default behavior
Installing the UI package does not create the wireless-engine enable marker, does not enable its init service and does not change OpenWrt network/firewall/DHCP/routing settings. Existing AP, switch, PVE and UI behavior remains on the legacy path.

## Optional test mode
Only after backing up the router and confirming that the configured AP API credentials are correct:

/usr/libexec/tgeek-wireless-engine-mode status

/usr/libexec/tgeek-wireless-engine-mode enable

Check the new runtime snapshot:

cat /var/run/tgeek-wireless/engine.json

Check the topology sample after a refresh:

cat /var/run/tgeek-topology/sample

The bridge passes only current wireless associations and discovered AP nodes. Stale and historical rows are not passed as current online evidence. Switch FDB and PVE data are not inputs to this engine.

## Immediate rollback to legacy wireless collection

/usr/libexec/tgeek-wireless-engine-mode disable

This stops/disables the new service, removes the mode marker and lets the next topology collection resume the legacy AP polling path. It does not uninstall the UI package or alter switch/PVE configuration.

For a full UI package downgrade, use the V1.2.27 stable install instructions from the release branch.

## Known validation limits
- Linksys, ASUS, Xiaomi, Omada, H3C and Ruijie currently have parser/provider fixtures, not broad model-level hardware certification.
- H3C NX54 has not been tested on hardware.
- TP-Link support here is Omada Open API only; standalone TP-Link AP APIs are not claimed.
- Mixed-vendor roaming, AP reboot and long-running operation still require real-router validation.
