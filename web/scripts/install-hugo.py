"""Install one pinned, checksum-verified official Hugo release, without sudo."""
from pathlib import Path
import hashlib
import io
import os
import platform
import tarfile
import urllib.request
import subprocess

VERSION = '0.172.3'
target = Path('.tools/hugo')
if target.exists():
    installed = subprocess.check_output([str(target.resolve()), 'version'], text=True)
    if f'v{VERSION}' not in installed:
        raise SystemExit('Cached Hugo version differs; remove .tools/hugo and rebuild.')
else:
    arch = {'x86_64': 'amd64', 'aarch64': 'arm64'}.get(platform.machine())
    if platform.system() != 'Linux' or arch is None:
        raise SystemExit('Use Linux amd64/arm64, or install pinned Hugo and build manually.')
    filename = f'hugo_{VERSION}_linux-{arch}.tar.gz'
    root = f'https://github.com/gohugoio/hugo/releases/download/v{VERSION}/'
    def fetch(name):
        with urllib.request.urlopen(root + name, timeout=90) as response:
            return response.read(100 * 1024 * 1024)
    checksums = fetch(f'hugo_{VERSION}_checksums.txt').decode()
    matches = [line.split()[0] for line in checksums.splitlines()
               if len(line.split()) == 2 and line.split()[1].lstrip('*') == filename]
    if len(matches) != 1:
        raise SystemExit('Expected exactly one official checksum.')
    archive = fetch(filename)
    if hashlib.sha256(archive).hexdigest() != matches[0]:
        raise SystemExit('Hugo checksum mismatch.')
    with tarfile.open(fileobj=io.BytesIO(archive), mode='r:gz') as source:
        member = source.getmember('hugo')
        if not member.isfile():
            raise SystemExit('Hugo archive member is not a regular file.')
        stream = source.extractfile(member)
        if stream is None:
            raise SystemExit('Hugo binary missing.')
        target.parent.mkdir(exist_ok=True)
        temporary = target.with_suffix('.tmp')
        temporary.write_bytes(stream.read())
        temporary.chmod(0o755)
        os.replace(temporary, target)
print(subprocess.check_output([str(target.resolve()), 'version'], text=True).strip())
