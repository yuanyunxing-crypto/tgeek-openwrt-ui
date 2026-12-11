#!/usr/bin/env bash
# Build with the official OpenWrt SDK; does not install anything on a router.
set -euo pipefail
root="$(cd "$(dirname "$0")/.." && pwd)"
version="$1"
case "$version" in
 24.10.5)
  archive=openwrt-sdk-24.10.5-x86-64_gcc-13.3.0_musl.Linux-x86_64.tar.zst
  digest=d3e8ea62fc1c12f93a9c808c2ef4c01b6e149ee240bcd5a74d15bebcbc385bdd
  ext=ipk;;
 25.12.6)
  archive=openwrt-sdk-25.12.6-x86-64_gcc-14.3.0_musl.Linux-x86_64.tar.zst
  digest=1864152619092e781fa36a401960c8e9ae42d6a364c44ee5f0b197ca5f3c0fcc
  ext=apk;;
 *) echo "Supported build baselines: 24.10.5, 25.12.6" >&2; exit 2;;
esac
output="$(realpath -m "$root/dist/$version")"
mkdir -p "$output"
work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cd "$work"
curl --fail --location --retry 3 --output "$archive" "https://downloads.openwrt.org/releases/$version/targets/x86/64/$archive"
printf '%s  %s\n' "$digest" "$archive" | sha256sum -c -
mkdir sdk
tar --zstd -xf "$archive" -C sdk --strip-components=1
cd sdk
./scripts/feeds update luci
./scripts/feeds install -p luci luci-base luci-theme-bootstrap luci-app-package-manager

mkdir -p package/tgeek-native
cp -a "$root/packages/." package/tgeek-native/
printf 'CONFIG_PACKAGE_luci-theme-tgeek=m\nCONFIG_PACKAGE_luci-app-tgeek-ui=m\n' >> .config
make defconfig
grep -E 'CONFIG_PACKAGE_(luci-theme-tgeek|luci-app-tgeek-ui|luci-base|luci-theme-bootstrap|luci-app-package-manager|flock)=' .config || true
# SDK selects all architecture-independent package targets; explicitly request our compile targets.
make -j2 V=s package/tgeek-native/luci-theme-tgeek/compile package/tgeek-native/luci-app-tgeek-ui/compile
find bin -type f \( -name "luci-theme-tgeek*.$ext" -o -name "luci-app-tgeek-ui*.$ext" -o -name "luci-i18n-tgeek-ui-zh-cn*.$ext" \) -exec cp -f {} "$output/" \;
find "$output" -name "luci-theme-tgeek*.$ext" | grep -q .
find "$output" -name "luci-app-tgeek-ui*.$ext" | grep -q .
# Preserve public build keys if generated; never publish private signing keys.
if [ "$ext" = apk ]; then
 find . -maxdepth 2 -type f \( -name 'key-build.pub' -o -name 'key-build.pem.pub' -o -name 'key-build.pub.pem' \) -exec cp -f {} "$output/" \;
fi
cd "$output"
sha256sum ./*."$ext" >SHA256SUMS
ls -lh
