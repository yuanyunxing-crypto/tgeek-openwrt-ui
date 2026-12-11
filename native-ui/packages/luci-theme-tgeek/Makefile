include $(TOPDIR)/rules.mk
PKG_VERSION:=1.0.11
PKG_RELEASE:=1
PKG_LICENSE:=Apache-2.0
LUCI_TITLE:=TGEEK minimal native LuCI theme
LUCI_DEPENDS:=+luci-base +luci-theme-bootstrap
LUCI_MINIFY_JS:=0
LUCI_MINIFY_CSS:=0
define Package/luci-theme-tgeek/prerm
#!/bin/sh
[ -n "$${IPKG_INSTROOT}" ] && exit 0
[ "$${PKG_UPGRADE:-0}" = 1 ] && exit 0
if [ "$(uci -q get luci.main.mediaurlbase)" = /luci-static/tgeek ]; then
	uci set luci.main.mediaurlbase=/luci-static/bootstrap || exit 1
fi
uci -q delete luci.themes.TGEEK || :
uci commit luci
endef
include $(TOPDIR)/feeds/luci/luci.mk
