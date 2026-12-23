#!/usr/bin/env python3
"""Lightweight Android 11 (AOSP ATD) emulator with agent controls.

droid.py install | start | stop | status
droid.py ui                  list on-screen elements with tap coordinates
droid.py tap X Y | tap-text TEXT | swipe X1 Y1 X2 Y2
droid.py type TEXT | key NAME (home back enter ...)
droid.py screenshot          -> prints the PNG path
droid.py adb ARGS...         anything else, e.g. adb install app.apk
"""
import hashlib, os, re, shlex, subprocess, sys, time, xml.etree.ElementTree as ET, zipfile
from pathlib import Path
from urllib.parse import urlparse

D = Path(os.environ.get('DROID_DIR', Path.home() / '.cache/droid')).resolve()
REPO = 'https://dl.google.com/android/repository/'
IMAGE = 'system-images/android-30/aosp_atd'
PACKAGES = [  # url, sha1, unpack directory
    ('platform-tools_r37.0.3-linux.zip', 'e1579b288a7ae4e9bc28dedec6a154d78b3c04ed', 'sdk'),
    ('emulator-linux_x64-16970787.zip', '5f7314368fc6c05c937f6991bb4106214dc389e7', 'sdk'),
    ('sys-img/aosp_atd/x86-30_r01.zip', 'ee28efbcf5b1fce3de69f0f6ef232ca1356b1131', 'sdk/' + IMAGE),
]
ADB, PID, LOG = D / 'sdk/platform-tools/adb', D / 'emu.pid', D / 'emu.log'
SERIAL = 'emulator-5554'
ARGS = {'tap': (2,), 'swipe': (4, 5), 'tap-text': (1,), 'type': (1,), 'key': (1,)}
KEYS = ('home back enter del forward_del tab space menu power search escape app_switch wakeup sleep '
        'volume_up volume_down dpad_up dpad_down dpad_left dpad_right dpad_center page_up page_down '
        'move_home move_end').split()  # input(1) silently ignores unknown names

def adb(*args, timeout=300, binary=False):
    r = subprocess.run([str(ADB), '-s', SERIAL, *args], capture_output=True, timeout=timeout)
    if r.returncode:
        sys.exit(r.stderr.decode(errors='replace') or r.stdout.decode(errors='replace'))
    return r.stdout if binary else r.stdout.decode(errors='replace')

def proxy():
    """(host, port) from HTTPS_PROXY, or None on a machine without one."""
    u = urlparse(os.environ.get('HTTPS_PROXY') or os.environ.get('https_proxy') or '')
    return (u.hostname, u.port) if u.hostname and u.port else None

def proxy_cas():
    """PEM certificates of a TLS-inspecting proxy, if this container has one."""
    f = Path(os.environ.get('PROXY_CA', '/root/.ccr/agent-proxy-ca.crt'))
    text = f.read_text() if proxy() and f.is_file() else ''
    return re.findall(r'-----BEGIN CERTIFICATE-----.*?-----END CERTIFICATE-----', text, re.S)

def trust_proxy_ca():
    """Android trusts only system certificates, so overlay them in memory (redone each boot)."""
    cas = proxy_cas()
    if not cas: return
    adb('root'); adb('wait-for-device')
    store = '/system/etc/security/cacerts'
    adb('shell', f'mountpoint -q {store} || (rm -rf /data/local/tmp/ca && cp -r {store} /data/local/tmp/ca '
                 f'&& mount -t tmpfs tmpfs {store} && cp /data/local/tmp/ca/* {store}/)')
    for i, pem in enumerate(cas):
        f = D / f'proxy-ca-{i}.pem'; f.write_text(pem + '\n')
        h = subprocess.run(['openssl', 'x509', '-subject_hash_old', '-noout', '-in', str(f)],
                           capture_output=True, text=True, check=True).stdout.strip()
        adb('push', str(f), f'{store}/{h}.{i}')
    adb('shell', f'chmod 644 {store}/* && chcon u:object_r:system_file:s0 {store} {store}/*')

def set_proxy():
    """Android's system proxy. 10.0.2.2 is the container as seen from the emulator."""
    if not proxy(): return adb('shell', 'settings', 'put', 'global', 'http_proxy', ':0')
    host, port = proxy()
    if host in ('127.0.0.1', 'localhost'): host = '10.0.2.2'
    adb('shell', 'settings', 'put', 'global', 'http_proxy', f'{host}:{port}')

def running():
    try:
        return b'-avd\0droid' in Path(f'/proc/{int(PID.read_text())}/cmdline').read_bytes()
    except (OSError, ValueError):
        return False

def install():
    (D / 'dl').mkdir(parents=True, exist_ok=True)
    for url, sha1, dest in PACKAGES:
        f, done = D / 'dl' / Path(url).name, D / 'dl' / (Path(url).name + '.done')
        if done.exists(): continue
        subprocess.run(['curl', '-fsSL', '--retry', '5', '-o', str(f), REPO + url], check=True)
        h = hashlib.sha1()
        with f.open('rb') as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b''): h.update(chunk)
        if h.hexdigest() != sha1: sys.exit(f'checksum mismatch: {f}')
        with zipfile.ZipFile(f) as z:
            for i in z.infolist():  # zipfile drops permissions, so restore them
                out = z.extract(i, D / dest)
                mode = i.external_attr >> 16
                if mode & 0o170000 == 0o120000:  # symlink
                    target = Path(out).read_text(); os.remove(out); os.symlink(target, out)
                elif mode: os.chmod(out, mode & 0o777)
        done.touch(); f.unlink()
    avd = D / 'avd/droid.avd'
    avd.mkdir(parents=True, exist_ok=True); (D / 'sdk/platforms').mkdir(exist_ok=True)
    (D / 'avd/droid.ini').write_text(f'path={avd}\ntarget=android-30\n')
    (avd / 'config.ini').write_text('\n'.join([
        'abi.type=x86', 'hw.cpu.arch=x86', 'hw.cpu.ncore=2', 'hw.ramSize=2048',
        'hw.lcd.width=720', 'hw.lcd.height=1280', 'hw.lcd.density=320',
        'disk.dataPartition.size=4G', f'image.sysdir.1={IMAGE}/x86/', 'tag.id=aosp_atd', '']))
    print('installed in', D)

def start():
    if not running():
        env = dict(os.environ, ANDROID_SDK_ROOT=str(D / 'sdk'), ANDROID_AVD_HOME=str(D / 'avd'))
        env['ANDROID_I_WANT_MY_TCG'] = 'yes'  # lets the emulator run on an emulated CPU
        p = subprocess.Popen([str(D / 'sdk/emulator/emulator'), '-avd', 'droid', '-accel', 'off',
            '-no-window', '-no-audio', '-no-boot-anim', '-gpu', 'swiftshader_indirect',
            '-no-snapshot', '-port', '5554'], env=env, stdout=LOG.open('w'),
            stderr=subprocess.STDOUT, start_new_session=True)
        PID.write_text(str(p.pid))
    subprocess.run([str(ADB), 'start-server'], capture_output=True)
    for _ in range(90):
        if not running(): sys.exit(f'emulator exited, see {LOG}')
        r = subprocess.run([str(ADB), '-s', SERIAL, 'shell', 'getprop', 'sys.boot_completed'],
                           capture_output=True, text=True, timeout=60)
        if r.stdout.strip() == '1':
            trust_proxy_ca(); set_proxy()
            adb('shell', 'setprop', 'debug.hwui.drawing_enabled', '1')  # or screenshots are black
            return print('booted')
        time.sleep(10)
    sys.exit('not booted yet; run start again to keep waiting')

def nodes():
    deadline = time.time() + 180  # right after a launch this can fail for a minute, with exit 0
    while True:
        adb('shell', 'rm -f /sdcard/ui.xml; uiautomator dump /sdcard/ui.xml')
        xml = adb('exec-out', 'cat', '/sdcard/ui.xml', binary=True)  # no redirects: exec-out quotes them
        if xml.startswith(b'<?xml'): break
        if time.time() > deadline:
            sys.exit('could not read the screen for 3 minutes; take a screenshot instead')
        time.sleep(5)
    for n in ET.fromstring(xml).iter('node'):
        label = n.get('text') or n.get('content-desc') or n.get('resource-id', '').split('/')[-1]
        x1, y1, x2, y2 = map(int, re.findall(r'\d+', n.get('bounds')))
        if label or n.get('clickable') == 'true':
            yield label, n.get('clickable') == 'true', (x1 + x2) // 2, (y1 + y2) // 2

def main(cmd, *a):
    if cmd not in ('install', 'status', 'stop') and not ADB.exists():
        sys.exit('not installed yet: run droid.py install first')
    if cmd in ARGS and len(a) not in ARGS[cmd]: sys.exit(__doc__)
    if cmd in ('tap', 'swipe') and not all(v.isdigit() for v in a): sys.exit(__doc__)
    if cmd == 'key' and a[0].lower() not in KEYS:
        sys.exit('unknown key; use one of: ' + ' '.join(KEYS))
    if cmd in (*ARGS, 'ui', 'screenshot', 'adb') and not running():
        sys.exit('emulator is not running: run droid.py start')
    if cmd == 'install': install()
    elif cmd == 'start': start()
    elif cmd == 'status': print('running' if running() else 'stopped')
    elif cmd == 'stop':
        if not running(): return print('not running')
        subprocess.run([str(ADB), '-s', SERIAL, 'emu', 'kill'], capture_output=True, timeout=60)
        for _ in range(60):
            if not running(): return print('stopped')
            time.sleep(2)
        sys.exit('still running')
    elif cmd == 'ui':
        for label, click, x, y in nodes(): print(f'{x:4} {y:4} {"*" if click else " "} {label}')
    elif cmd == 'tap': adb('shell', 'input', 'tap', *a)
    elif cmd == 'tap-text':
        hits = [n for n in nodes() if a[0].lower() in n[0].lower()]
        if not hits: sys.exit('no element matches')
        adb('shell', 'input', 'tap', str(hits[0][2]), str(hits[0][3])); print('tapped', hits[0][0])
    elif cmd == 'swipe': adb('shell', 'input', 'swipe', *a)
    elif cmd == 'type': adb('shell', 'input text ' + shlex.quote(a[0].replace(' ', '%s')))
    elif cmd == 'key': adb('shell', 'input', 'keyevent', 'KEYCODE_' + a[0].upper())
    elif cmd == 'screenshot':
        png = D / 'screen.png'; png.write_bytes(adb('exec-out', 'screencap', '-p', binary=True)); print(png)
    elif cmd == 'adb': sys.stdout.write(adb(*a, timeout=900))
    else: sys.exit(__doc__)

if __name__ == '__main__':
    main(*sys.argv[1:]) if len(sys.argv) > 1 else sys.exit(__doc__)
