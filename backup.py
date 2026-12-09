"""Backup local consistente do banco SQLite, sem expor dados ao site."""
import os, pathlib, sqlite3, datetime, shutil
root=pathlib.Path(__file__).resolve().parent
src=pathlib.Path(os.environ.get('JV_DATA_DIR',str(root/'private-data'))).resolve()/'portfolio.sqlite3'
if not src.exists():raise SystemExit('Banco não encontrado. Execute o servidor primeiro.')
folder=pathlib.Path(os.environ.get('JV_BACKUP_DIR',str(root.parent/'JV-Backups'))).resolve();folder.mkdir(parents=True,exist_ok=True)
if folder==root or folder.is_relative_to(root):raise SystemExit('Use uma pasta de backup fora do site.')
name=folder/datetime.datetime.now().strftime('JV-%Y%m%d-%H%M%S-%f');name.mkdir(mode=0o700)
with sqlite3.connect(src) as source,sqlite3.connect(name/'portfolio.sqlite3') as dest:source.backup(dest)
if (root/'assets/catalog-uploads').is_dir():shutil.copytree(root/'assets/catalog-uploads',name/'catalog-uploads')
try:os.chmod(name/'portfolio.sqlite3',0o600)
except OSError:pass
print('Backup criado em:',name)
