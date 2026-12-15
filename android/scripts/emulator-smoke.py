"""Verify that the built APK installs and renders its native launch screen."""

import subprocess
import sys
import xml.etree.ElementTree as ET


def adb(*arguments):
    return subprocess.check_output(['adb', *arguments], text=True, timeout=40)


print(adb('install', '-r', sys.argv[1]).strip())
launch = adb('shell', 'am', 'start', '-W', '-n', 'id.mrkx.aicontrol/.MainActivity')
if 'Status: ok' not in launch:
    raise RuntimeError(f'MainActivity could not start:\n{launch}')

dump_path = '/sdcard/mrkx-launch.xml'
adb('shell', 'uiautomator', 'dump', dump_path)
layout = ET.fromstring(adb('exec-out', 'cat', dump_path))
visible = {node.get('text', '').casefold() for node in layout.iter('node')
           if node.get('package') == 'id.mrkx.aicontrol'}
expected = {'MRKX AI Control', 'Alamat dashboard HTTPS',
            'Masuk ke dashboard di browser', 'Periksa koneksi'}
missing = {text for text in expected if text.casefold() not in visible}
if missing:
    raise RuntimeError(f'Launch screen is missing controls: {sorted(missing)}')
print('PASS: APK installed and native launch controls rendered.')
