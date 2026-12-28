from pathlib import Path
import os
import subprocess
import tarfile
import tempfile

HERE = Path(__file__).resolve().parent
REPO = Path(__file__).resolve().parents[2]
RELEASE_DIR = REPO / 'release/v1.3.6-r3-sks3200-preview'
FIXTURES = RELEASE_DIR if RELEASE_DIR.is_dir() else HERE
INSTALLER = FIXTURES / ('install-sks3200.sh' if FIXTURES == RELEASE_DIR else 'install-sks3200-online.sh')
SOURCE = INSTALLER.read_text()
APK = 'luci-app-tgeek-ui-1.3.6-r3.apk'
IPK = 'luci-app-tgeek-ui_1.3.6-3_all.ipk'


def test_case(release, *, installed=True, corrupt=False, existing=None, bad_key=False,
              cached_key=False, meter=None, install_fail=False):
    with tempfile.TemporaryDirectory(prefix='sks-install-test-') as tmp:
        root = Path(tmp)
        for directory in ('tmp', 'root', 'bin', 'etc/config', 'etc/tgeek-panel', 'etc/apk/keys', 'etc/init.d'):
            (root / directory).mkdir(parents=True, exist_ok=True)
        (root / 'etc/openwrt_release').write_text("DISTRIB_RELEASE='" + release + "'\n")
        (root / 'etc/config/luci').write_text('existing luci config\n')
        (root / 'etc/config/tgeek_meter').write_text('existing meter config\n')
        (root / 'etc/tgeek-panel/switches.json').write_text('existing switch config\n')
        app = root / 'tmp' / (APK if release.startswith('25') else IPK)
        if existing == 'valid':
            app.write_bytes((FIXTURES / app.name).read_bytes())
        elif existing == 'invalid':
            app.write_text('preserve this user file')
        key = root / 'etc/apk/keys/tgeek-ui-sks3200-r3.pem'
        if bad_key:
            key.write_text('preserve this existing key')
        key_cache = root / 'tmp/tgeek-ui-sks3200-preview.pem'
        if cached_key:
            key_cache.write_bytes((FIXTURES / key_cache.name).read_bytes())
        if meter is not None:
            (root / 'meter-enabled').write_text(str(meter[0]))
            (root / 'meter-running').write_text(str(meter[1]))
            meter_script = root / 'etc/init.d/tgeek-lan-meter'
            meter_script.write_text('''#!/bin/sh
case "$1" in
  enabled) [ "$(cat "$MOCK_ROOT/meter-enabled")" = 1 ];;
  running) [ "$(cat "$MOCK_ROOT/meter-running")" = 1 ];;
  disable) echo 0 > "$MOCK_ROOT/meter-enabled";;
  stop) echo 0 > "$MOCK_ROOT/meter-running";;
  start) echo 1 > "$MOCK_ROOT/meter-running";;
  *) exit 9;;
esac
''')
            meter_script.chmod(0o755)

        mock_curl = '''#!/bin/sh
set -eu
while [ "$#" -gt 0 ]; do
  case "$1" in -o) dest="$2"; shift 2;; --retry|--connect-timeout|--max-time) shift 2;; -*) shift;; *) url="$1"; shift;; esac
done
echo "$url" >> "$MOCK_ROOT/downloads.log"
if [ "${MOCK_CORRUPT:-0}" = 1 ]; then echo corrupt > "$dest"; exit 0; fi
cp "$MOCK_FIXTURES/${url##*/}" "$dest"
'''
        mock_apk = '''#!/bin/sh
echo "$*" >> "$MOCK_ROOT/apk.log"
case "$1" in
  info) [ "$MOCK_INSTALLED" = 1 ]; exit $?;;
  verify) [ -s "$MOCK_ROOT/etc/apk/keys/tgeek-ui-sks3200-r3.pem" ]; exit $?;;
  update) exit 0;;
  add) if [ -e "$MOCK_ROOT/meter-enabled" ]; then echo 1 > "$MOCK_ROOT/meter-enabled"; echo 1 > "$MOCK_ROOT/meter-running"; fi
       [ "${MOCK_INSTALL_FAIL:-0}" != 1 ] || exit 42; exit 0;;
  *) exit 9;;
esac
'''
        mock_opkg = '''#!/bin/sh
echo "$*" >> "$MOCK_ROOT/opkg.log"
case "$1" in
  status) [ "$MOCK_INSTALLED" = 1 ] && echo 'Status: install user installed'; exit 0;;
  update) exit 0;;
  install) if [ -e "$MOCK_ROOT/meter-enabled" ]; then echo 1 > "$MOCK_ROOT/meter-enabled"; echo 1 > "$MOCK_ROOT/meter-running"; fi
           [ "${MOCK_INSTALL_FAIL:-0}" != 1 ] || exit 42; exit 0;;
  *) exit 9;;
esac
'''
        for name, body in [('curl', mock_curl), ('apk', mock_apk), ('opkg', mock_opkg)]:
            path = root / 'bin' / name
            path.write_text(body)
            path.chmod(0o755)

        source = SOURCE
        for path in ['/etc/openwrt_release', '/etc/apk/keys', '/etc/config/luci',
                     '/etc/config/tgeek_meter', '/etc/tgeek-panel', '/etc/init.d/tgeek-lan-meter', '/tmp/tgeek-',
                     '/root/tgeek-']:
            source = source.replace(path, str(root) + path)
        source = source.replace('TGE_APP="/tmp/$TGE_NAME"', 'TGE_APP="' + str(root) + '/tmp/$TGE_NAME"')
        source = source.replace(' -C / "$@"', ' -C "' + str(root) + '" "$@"')
        env = dict(os.environ, PATH=str(root / 'bin') + ':/usr/bin:/bin', MOCK_ROOT=str(root),
                   MOCK_FIXTURES=str(FIXTURES), MOCK_INSTALLED='1' if installed else '0',
                   MOCK_CORRUPT='1' if corrupt else '0', MOCK_INSTALL_FAIL='1' if install_fail else '0')
        env.pop('TGEEK_GITHUB_PROXY', None)
        result = subprocess.run(['sh'], input=source, text=True, env=env, capture_output=True)
        if meter is not None and not corrupt and existing != 'invalid' and not bad_key:
            assert int((root / 'meter-enabled').read_text()) == meter[0], 'service auto-start was not preserved'
            assert int((root / 'meter-running').read_text()) == meter[1], 'service running state was not preserved'
        if corrupt or existing == 'invalid' or bad_key or install_fail or not release.startswith(('24.10.', '25.12.')):
            assert result.returncode != 0, (release, result.stdout, result.stderr)
            if not install_fail:
                assert not (root / 'apk.log').exists() or 'add ' not in (root / 'apk.log').read_text()
            if existing == 'invalid':
                assert app.read_text() == 'preserve this user file'
            if bad_key:
                assert key.read_text() == 'preserve this existing key'
            return
        assert result.returncode == 0, (release, result.stdout, result.stderr)
        assert app.exists() == (existing == 'valid'), 'only newly downloaded temp files are cleaned'
        assert not key.exists(), 'temporary preview verification key must be cleaned'
        assert key_cache.exists() == cached_key, 'pre-existing offline key must be preserved'
        if cached_key and existing == 'valid':
            assert not (root / 'downloads.log').exists(), 'existing offline files do not require downloads'
        assert not list((root / 'tmp').glob('tgeek-ui-key.*'))
        assert not (root / 'tmp/tgeek-sks3200').exists(), 'no install directory should be created'
        backups = list((root / 'root').glob('tgeek-ui-backup.*'))
        assert len(backups) == 1 and backups[0].is_file()
        with tarfile.open(backups[0], 'r:gz') as archive:
            assert archive.extractfile('etc/config/luci').read() == b'existing luci config\n'
            assert archive.extractfile('etc/tgeek-panel/switches.json').read() == b'existing switch config\n'
        manager = 'apk' if release.startswith('25') else 'opkg'
        log = (root / (manager + '.log')).read_text()
        assert ('add ' if manager == 'apk' else 'install ') in log
        assert 'luci-theme-tgeek' not in log and '--no-network' not in log
        assert ('update\n' in log) == (not installed)


test_case('25.12.6')
test_case('25.12.7', installed=False)
test_case('24.10.8', installed=False)
test_case('24.10.8', existing='valid')
test_case('25.12.6', existing='valid', cached_key=True)
test_case('25.12.6', corrupt=True)
test_case('25.12.6', existing='invalid')
test_case('25.12.6', bad_key=True)
for state in [(0, 0), (0, 1), (1, 0), (1, 1)]:
    test_case('25.12.6', meter=state)
    test_case('24.10.8', meter=state)
test_case('25.12.6', meter=(0, 0), install_fail=True)
test_case('23.05.5')
print('PASS: app-only installer, dependency indexes, temp cleanup, signatures, backups and collision safety')
