#!/usr/bin/env python3
"""User-run STB persistence repair. No formatting, OS migration, ports or credentials."""
import argparse, contextlib, sqlite3, fcntl, gzip, hashlib, json, os, re, shutil, stat, subprocess, sys, tarfile, time, urllib.request
from pathlib import Path

SSD=Path('/srv/mrk-ssd')
STATE=SSD/'ai-headquarters/persistence'
EMMC=Path('/dev/mmcblk2')
MOUNT=Path('/mnt/mrkarir-emmc')
DATA=MOUNT/'mrkarir-stb'
CONTAINER='mrkx-n8n'

def run(*args, capture=True, check=True, env=None, timeout=120):
    return subprocess.run([str(a) for a in args],text=True,stdout=subprocess.PIPE if capture else None,stderr=subprocess.PIPE if capture else None,check=check,env=env,timeout=timeout)

def say(message):
    print(time.strftime('%Y-%m-%d %H:%M:%S'),message,flush=True)

def atomic(path, text, mode=0o600):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_name(path.name+'.tmp');temp.write_text(text);temp.chmod(mode);os.replace(temp,path)

def sha_file(path):
    h=hashlib.sha256()
    with open(path,'rb',buffering=0) as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
    return h.hexdigest()

def tree_manifest(path):
    entries={}
    for parent,dirs,files in os.walk(path,followlinks=False):
        for name in dirs+files:
            p=Path(parent)/name;s=p.lstat();rel=str(p.relative_to(path))
            if stat.S_ISLNK(s.st_mode):value=('link',os.readlink(p))
            elif stat.S_ISREG(s.st_mode):value=('file',sha_file(p))
            elif stat.S_ISDIR(s.st_mode):value=('dir',)
            else:raise RuntimeError('Special file in application data; review before migration.')
            entries[rel]=(value,s.st_uid,s.st_gid,stat.S_IMODE(s.st_mode))
    return entries

def unit_name(path):
    return run('systemd-escape','--path','--suffix=mount',path).stdout.strip()

def save_unit(name, text):
    if not re.fullmatch(r'[a-zA-Z0-9_.@\\-]+',name):raise RuntimeError('Unsafe unit name')
    atomic(Path('/etc/systemd/system')/name,text,0o644)

def inspect_n8n():
    obj=json.loads(run('docker','inspect',CONTAINER).stdout)[0]
    env=dict(x.split('=',1) for x in obj['Config'].get('Env',[]) if '=' in x)
    if env.get('DB_TYPE','sqlite')!='sqlite':raise RuntimeError('External n8n database detected; database migration needs its own verified backup.')
    mounts=[x for x in obj.get('Mounts',[]) if x['Destination']=='/home/node/.n8n']
    if len(mounts)!=1:raise RuntimeError('Expected one persistent n8n data mount; refusing to guess a data path.')
    source=Path(mounts[0]['Source']).resolve()
    if not source.is_dir() or source in [Path('/'),SSD,Path('/var/lib/docker')]:raise RuntimeError('Invalid data directory')
    if not (source/'database.sqlite').is_file():raise RuntimeError('n8n database.sqlite missing; refusing to create an empty database.')
    return obj,source

def backup_emmc():
    """Back up user area plus boot0/1 and compare decompressed SHA with raw device."""
    marker=STATE/'verified-emmc.json'
    if marker.exists():
        saved=json.loads(marker.read_text())
        for item in saved['images']:
            path=Path(item['path'])
            if not path.is_file() or sha_file(path)!=item['compressed_sha256']:raise RuntimeError('Existing eMMC backup checksum failed.')
        say('Verified existing eMMC backup receipt.');return
    mount_info=json.loads(run('lsblk','-J','-o','NAME,MOUNTPOINTS',EMMC).stdout)
    def mounted(nodes):
        return any(any(x for x in n.get('mountpoints',[])) or mounted(n.get('children',[])) for n in nodes)
    if mounted(mount_info['blockdevices']):raise RuntimeError('eMMC is already mounted without this tool backup receipt. No changes made to eMMC.')
    size=int(run('blockdev','--getsize64',EMMC).stdout)
    if shutil.disk_usage(SSD).free<size+1024**3:raise RuntimeError('SSD needs raw eMMC size plus 1 GiB of free space for backup.')
    backup=STATE/'emmc-original';backup.mkdir(mode=0o700,parents=True,exist_ok=True)
    images=[]
    for device in [EMMC,Path(str(EMMC)+'boot0'),Path(str(EMMC)+'boot1')]:
        if not device.exists():raise RuntimeError(f'{device.name} missing; backup incomplete.')
        target=backup/(device.name+'.img.gz');temporary=target.with_suffix('.gz.tmp');digest=hashlib.sha256();written=0;last=0
        say(f'Reading {device.name}; this can take several minutes. Original device is read only.')
        with device.open('rb',buffering=0) as src,gzip.open(temporary,'wb',compresslevel=1) as out:
            for chunk in iter(lambda:src.read(4*1024*1024),b''):
                digest.update(chunk);out.write(chunk);written+=len(chunk)
                if time.monotonic()-last>30:say(f'{device.name}: {written//1024**2} MiB copied');last=time.monotonic()
        with temporary.open('rb') as f:os.fsync(f.fileno())
        with gzip.open(temporary,'rb') as f:
            h=hashlib.sha256()
            for chunk in iter(lambda:f.read(4*1024*1024),b''):h.update(chunk)
        if h.hexdigest()!=digest.hexdigest() or sha_file(device)!=digest.hexdigest():raise RuntimeError('eMMC image verification failed or source changed. No eMMC writes performed.')
        temporary.chmod(0o600);os.replace(temporary,target)
        images.append({'path':str(target),'raw_sha256':digest.hexdigest(),'compressed_sha256':sha_file(target)})
    atomic(marker,json.dumps({'images':images,'device':str(EMMC),'created_at':time.time()},indent=2))
    say('Raw user area and both boot partitions have verified backups on SSD.')

def mount_emmc():
    if run('blkid','-s','TYPE','-o','value',str(EMMC)+'p4').stdout.strip()!='btrfs':raise RuntimeError('Expected the existing Btrfs partition mmcblk2p4; no formatting will be attempted.')
    uuid=run('blkid','-s','UUID','-o','value',str(EMMC)+'p4').stdout.strip()
    if not re.fullmatch(r'[a-fA-F0-9-]+',uuid):raise RuntimeError('Invalid eMMC filesystem UUID')
    MOUNT.mkdir(parents=True,exist_ok=True);name=unit_name(MOUNT)
    if not os.path.ismount(MOUNT):run('mount','-t','btrfs','-o','rw,nosuid,nodev,noatime',f'UUID={uuid}',MOUNT)
    actual=run('findmnt','-n','-o','UUID','--target',MOUNT).stdout.strip()
    if actual!=uuid:raise RuntimeError('Mountpoint belongs to another filesystem.')
    save_unit(name,f'[Unit]\nDescription=Existing eMMC data partition for STB persistence\nBefore=docker.service\n[Mount]\nWhat=/dev/disk/by-uuid/{uuid}\nWhere={MOUNT}\nType=btrfs\nOptions=nosuid,nodev,noatime\n[Install]\nWantedBy=multi-user.target\n')
    DATA.mkdir(mode=0o700,exist_ok=True);run('systemctl','daemon-reload');run('systemctl','enable',name)
    return name

def migrate_n8n(emmc_unit):
    obj,source=inspect_n8n();target=DATA/'n8n';bind=unit_name(source)
    if os.path.ismount(source):
        if (source.stat().st_dev,source.stat().st_ino)!=(target.stat().st_dev,target.stat().st_ino):raise RuntimeError('Existing n8n source is an unexpected mount.')
        say('n8n data already points to the internal eMMC.');return bind
    if source.is_symlink() or '\n' in str(source) or ' ' in str(source):raise RuntimeError('Unsupported source path')
    if target.exists() and any(target.iterdir()):raise RuntimeError('Destination contains an earlier copy but is not bound. Review it before retrying; neither copy was deleted.')
    needed=int(run('du','-sb',source).stdout.split()[0]);free=shutil.disk_usage(DATA).free
    if free<needed+512*1024**2:raise RuntimeError('Internal eMMC does not have enough free space for n8n data plus 512 MiB headroom. Original SSD data retained.')
    backup=STATE/'n8n-container-before.json';atomic(backup,json.dumps(obj,indent=2)) # contains private config: root-only, never uploaded
    running=obj['State']['Running'];mounted=False
    try:
        if running:run('docker','stop','--time','90',CONTAINER,timeout=110)
        target.mkdir(mode=0o700,exist_ok=True);run('cp','-a',str(source)+'/.',str(target)+'/',timeout=600)
        shutil.copystat(source,target);os.chown(target,source.stat().st_uid,source.stat().st_gid)
        if tree_manifest(source)!=tree_manifest(target):raise RuntimeError('n8n copy verification failed; original retained.')
        os.sync()
        parent=source.parent
        save_unit(bind,f'[Unit]\nDescription=Persistent internal n8n data\nRequires={emmc_unit}\nAfter={emmc_unit}\nRequiresMountsFor={parent}\nBefore=docker.service\n[Mount]\nWhat={target}\nWhere={source}\nType=none\nOptions=bind\n[Install]\nWantedBy=multi-user.target\n')
        run('systemctl','daemon-reload');run('systemctl','enable',bind);run('systemctl','start',bind);mounted=True
        run('docker','start',CONTAINER)
        health()
        atomic(STATE/'n8n-migration.json',json.dumps({'source':str(source),'target':str(target),'bind_unit':bind,'created_at':time.time()},indent=2))
        say('n8n database, credentials config and workflow data now use internal eMMC. Original copy retained on SSD.')
        return bind
    except Exception:
        if mounted:
            run('docker','stop','--time','90',CONTAINER,check=False,timeout=110)
            run('systemctl','stop',bind,check=False);run('systemctl','disable',bind,check=False)
        if running:run('docker','start',CONTAINER,check=False)
        raise

def health():
    for attempt in range(60):
        try:
            with urllib.request.urlopen('http://127.0.0.1:5678/healthz',timeout=5) as r:
                if r.status==200 and json.load(r).get('status')=='ok':say('n8n ready (HTTP 200).');return
        except Exception:pass
        time.sleep(5)
    raise RuntimeError('n8n was not ready within 5 minutes; no repeated restart loop was started.')

def backup_n8n_data():
    _,source=inspect_n8n()
    if shutil.disk_usage(SSD).free<512*1024**2:raise RuntimeError('SSD backup storage has less than 512 MiB free.')
    backup=STATE/'data-backups'/time.strftime('%Y%m%d-%H%M%S');backup.mkdir(mode=0o700,parents=True,exist_ok=False)
    dest=backup/'database.sqlite'
    with sqlite3.connect('file:'+str(source/'database.sqlite')+'?mode=ro',uri=True,timeout=30) as origin,sqlite3.connect(dest) as copy:
        origin.backup(copy,pages=256,sleep=0.05)
        if copy.execute('PRAGMA integrity_check').fetchone()[0]!='ok':raise RuntimeError('n8n SQLite backup integrity check failed.')
    archive=backup/'n8n-private-config-and-files.tar.gz'
    total=sum(x.stat().st_size for x in source.rglob('*') if x.is_file() and not x.is_symlink())
    if total>2*1024**3:raise RuntimeError('n8n data exceeds 2 GiB: database copy saved, full file archive needs a larger backup policy.')
    def exclude_live_db(info):
        name=Path(info.name).name
        return None if name in ['database.sqlite','database.sqlite-wal','database.sqlite-shm'] else info
    with tarfile.open(archive,'w:gz') as tar:tar.add(source,arcname='n8n-data',filter=exclude_live_db)
    atomic(backup/'SHA256SUMS',sha_file(dest)+'  database.sqlite\n'+sha_file(archive)+'  '+archive.name+'\n')
    say('Consistent n8n SQLite backup and private config archive saved on SSD (not uploaded).')

def snapshot_sites():
    if not os.path.ismount(MOUNT):raise RuntimeError('eMMC is not mounted; refusing to write backups to the USB root by accident.')
    backup_n8n_data()
    destination=DATA/'website-snapshots';destination.mkdir(mode=0o700,exist_ok=True)
    for repo in ['mrkarir-ai','peluangku-web']:
        req=urllib.request.Request(f'https://api.github.com/repos/Mrkus-Dev/{repo}/branches/main',headers={'User-Agent':'Kusnadi-STB-backup/1'})
        with urllib.request.urlopen(req,timeout=30) as r:commit=json.load(r)['commit']['sha']
        if not re.fullmatch('[a-f0-9]{40}',commit):raise RuntimeError('Invalid source commit')
        archive=destination/f'{repo}-{commit}.tar.gz'
        if not archive.exists():
            if shutil.disk_usage(destination).free<256*1024**2:raise RuntimeError('eMMC low on space; previous snapshots retained.')
            temp=archive.with_suffix('.gz.tmp');size=0
            with urllib.request.urlopen(f'https://codeload.github.com/Mrkus-Dev/{repo}/tar.gz/{commit}',timeout=60) as r,temp.open('wb') as f:
                for chunk in iter(lambda:r.read(1024*1024),b''):
                    size+=len(chunk)
                    if size>128*1024**2:raise RuntimeError('Repository snapshot exceeds the 128 MiB safety limit.')
                    f.write(chunk)
            with tarfile.open(temp,'r:gz') as tar:
                if not tar.getmembers():raise RuntimeError('Empty repository archive')
            os.replace(temp,archive)
        atomic(archive.with_suffix('.gz.sha256'),sha_file(archive)+'  '+archive.name+'\n')
        say(f'{repo}: repository and articles snapshot saved internally at commit {commit[:12]}.')
    os.sync()

def hermes_setup(emmc_unit):
    # Do not overwrite another agent's profile, service, API keys, or model selection.
    known=shutil.which('hermes')
    existing=run('systemctl','list-unit-files','--no-legend','--no-pager').stdout
    hermes_units=[line.split()[0] for line in existing.splitlines() if 'hermes' in line.lower() and line.split()[0].endswith('.service')]
    home=DATA/'hermes';launcher=Path('/root/.local/bin/hermes')
    if known or hermes_units or (launcher.exists() and home.exists()) or (Path('/root/.hermes').exists() and not home.exists()):
        say('Existing Hermes installation/service detected: retained. Verify its HERMES_HOME before migrating it.');return False
    if shutil.disk_usage(DATA).free<2*1024**3: say('Hermes installation deferred: internal eMMC has less than 2 GiB free. n8n remains preserved.');return False
    installer=STATE/'hermes-official-install.sh'
    with urllib.request.urlopen('https://hermesagent.com/install.sh',timeout=60) as r:atomic(installer,r.read(4*1024*1024).decode(),0o700)
    atomic(installer.with_suffix('.sha256'),sha_file(installer)+'\n')
    home.mkdir(mode=0o700,exist_ok=True)
    env=os.environ.copy();env['HERMES_HOME']=str(home)
    log=STATE/'hermes-install.log'
    say('Installing official Hermes without browser/desktop extras; private log remains on STB.')
    with log.open('w') as output:
        result=subprocess.run(['bash',str(installer),'--non-interactive','--skip-browser','--skip-computer-use'],env=env,stdout=output,stderr=subprocess.STDOUT,timeout=1800)
    log.chmod(0o600)
    if result.returncode or not launcher.exists():say('Hermes installer needs local review; see private hermes-install.log.');return False
    # Provider login cannot be invented. No fake working service, free key, or open API is created.
    atomic(STATE/'hermes-next-step.txt',f"HERMES_HOME={home} {launcher} setup\nHERMES_HOME={home} {launcher} gateway install --system\nHERMES_HOME={home} {launcher} gateway start --system\nHERMES_HOME={home} {launcher} gateway status --system\n")
    say('Hermes installed internally. Provider/channel setup is still required securely on STB; see hermes-next-step.txt.');return False

def install_jobs(bind,emmc_unit):
    target=Path('/usr/local/lib/mrkarir-stb/persist.py');target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(__file__,target);target.chmod(0o700)
    atomic('/etc/systemd/system/docker.service.d/mrkarir-storage.conf',f'[Unit]\nRequires={bind}\nAfter={bind}\nRequiresMountsFor=/srv/mrk-ssd /var/lib/docker /var/lib/containerd\n',0o644)
    save_unit('mrkarir-n8n-readiness.service',f'[Unit]\nDescription=Wait for existing n8n startup\nRequires=docker.service\nAfter=docker.service network-online.target\n[Service]\nType=oneshot\nExecStart=/usr/bin/python3 {target} health\nTimeoutStartSec=420\nRemainAfterExit=yes\n[Install]\nWantedBy=multi-user.target\n')
    save_unit('mrkarir-website-snapshot.service',f'[Unit]\nDescription=Verified public website source snapshots on eMMC\nWants=network-online.target\nAfter=network-online.target {emmc_unit}\nRequires={emmc_unit}\n[Service]\nType=oneshot\nUMask=0077\nExecStart=/usr/bin/python3 {target} snapshot\nTimeoutStartSec=600\n')
    save_unit('mrkarir-website-snapshot.timer','[Unit]\nDescription=Daily website source backup\n[Timer]\nOnCalendar=daily\nRandomizedDelaySec=15m\nPersistent=true\n[Install]\nWantedBy=timers.target\n')
    run('systemctl','daemon-reload');run('systemctl','enable','docker','cloudflared','mrkarir-n8n-readiness.service');run('systemctl','enable','--now','mrkarir-website-snapshot.timer')
    run('docker','update','--restart','unless-stopped',CONTAINER)
    run('systemctl','start','mrkarir-n8n-readiness.service',timeout=450)

def main():
    ap=argparse.ArgumentParser();ap.add_argument('action',choices=['apply','health','snapshot']);args=ap.parse_args()
    os.umask(0o077)
    if args.action=='health':health();return
    if os.geteuid()!=0:raise RuntimeError('Run on STB as root; this is not a remote execution tool.')
    if args.action=='snapshot':snapshot_sites();return
    if not Path('/run/systemd/system').is_dir():raise RuntimeError('systemd host required')
    for command in ['docker','systemctl','systemd-escape','mount','findmnt','blkid','lsblk','blockdev','cp','du']:
        if not shutil.which(command):raise RuntimeError(f'Required command missing: {command}')
    if not os.path.ismount(SSD):raise RuntimeError('SSD /srv/mrk-ssd is not mounted. Refusing to write to the USB root.')
    if Path('/sys/class/block/mmcblk2/device/type').read_text().strip()!='MMC':raise RuntimeError('mmcblk2 is not confirmed as eMMC')
    STATE.mkdir(mode=0o700,parents=True,exist_ok=True);STATE.chmod(0o700)
    with (STATE/'apply.lock').open('w') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        inspect_n8n();backup_emmc();emmc=mount_emmc();bind=migrate_n8n(emmc);install_jobs(bind,emmc);snapshot_sites();hermes_setup(emmc)
        say('Persistence repair completed for n8n and website snapshots. No format, OS replacement, port exposure, automatic reboot, or claim of configured Hermes provider.')

if __name__=='__main__':
    try:main()
    except KeyboardInterrupt:say('Interrupted; existing data and raw backup retained.');sys.exit(130)
    except Exception as e:
        # Do not print subprocess argv/env/output: those can contain private configuration.
        say('STOP: '+(str(e) if not isinstance(e,subprocess.CalledProcessError) else 'A system command failed; local review required.'))
        sys.exit(1)
