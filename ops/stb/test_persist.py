import importlib.util,json,os,sqlite3,subprocess,tempfile,unittest
from pathlib import Path
from unittest.mock import patch

spec=importlib.util.spec_from_file_location('persist',Path(__file__).with_name('persist.py'))
persist=importlib.util.module_from_spec(spec);spec.loader.exec_module(persist)

class PersistenceTests(unittest.TestCase):
 def test_copy_manifest_preserves_symlinks_and_permissions(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);source=root/'source';target=root/'target';source.mkdir();target.mkdir()
   (source/'config').write_text('private-example');(source/'config').chmod(0o600)
   (source/'link').symlink_to('config');subprocess.run(['cp','-a',str(source)+'/.',str(target)+'/'],check=True)
   self.assertEqual(persist.tree_manifest(source),persist.tree_manifest(target))
   (target/'config').write_text('changed');self.assertNotEqual(persist.tree_manifest(source),persist.tree_manifest(target))
 def test_special_file_stops_migration(self):
  with tempfile.TemporaryDirectory() as d:
   os.mkfifo(Path(d)/'fifo')
   with self.assertRaisesRegex(RuntimeError,'Special file'):persist.tree_manifest(Path(d))
 def test_verified_raw_backup_and_corruption_detection(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);device=root/'mmcblk2';device.write_bytes(bytes(range(255))*200)
   for suffix in ['boot0','boot1']:Path(str(device)+suffix).write_bytes(b'boot-bytes-'+suffix.encode())
   original=device.read_bytes();state=root/'state';state.mkdir()
   def fake_run(*args,**kwargs):
    output=json.dumps({'blockdevices':[{'mountpoints':[None],'children':[]}]}) if args[0]=='lsblk' else str(len(original))
    return subprocess.CompletedProcess(args,0,output,'')
   with patch.object(persist,'SSD',root),patch.object(persist,'STATE',state),patch.object(persist,'EMMC',device),patch.object(persist,'run',fake_run):
    persist.backup_emmc();self.assertEqual(original,device.read_bytes())
    receipt=json.loads((state/'verified-emmc.json').read_text());self.assertEqual(len(receipt['images']),3)
    Path(receipt['images'][0]['path']).write_bytes(b'corrupt')
    with self.assertRaisesRegex(RuntimeError,'checksum'):persist.backup_emmc()
 def test_mounted_emmc_is_not_written_before_backup(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);device=root/'mmc';device.write_bytes(b'keep');state=root/'state';state.mkdir()
   result=subprocess.CompletedProcess([],0,json.dumps({'blockdevices':[{'mountpoints':['/in-use']}]}),'')
   with patch.object(persist,'STATE',state),patch.object(persist,'EMMC',device),patch.object(persist,'run',return_value=result):
    with self.assertRaisesRegex(RuntimeError,'already mounted'):persist.backup_emmc()
    self.assertEqual(device.read_bytes(),b'keep')
 def test_online_sqlite_backup_contains_committed_wal_data(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);source=root/'n8n';source.mkdir();state=root/'state';state.mkdir()
   db=sqlite3.connect(source/'database.sqlite');db.execute('PRAGMA journal_mode=WAL');db.execute('CREATE TABLE workflows(id TEXT)');db.execute("INSERT INTO workflows VALUES('kept')");db.commit()
   (source/'config').write_text('example-encryption-config')
   with patch.object(persist,'SSD',root),patch.object(persist,'STATE',state),patch.object(persist,'inspect_n8n',return_value=({},source)):
    persist.backup_n8n_data()
   backup=list((state/'data-backups').glob('*/database.sqlite'))[0]
   with sqlite3.connect(backup) as copy:self.assertEqual(copy.execute('SELECT id FROM workflows').fetchone()[0],'kept')
   self.assertTrue(backup.with_name('n8n-private-config-and-files.tar.gz').is_file());db.close()

if __name__=='__main__':unittest.main()
