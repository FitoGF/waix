with open('/data/data/com.termux/files/home/waix/bin/drive-backup.sh', 'r') as f:
    content = f.read()
content = content.replace('--include "keys.env"', '# keys.env excluido de la nube')
with open('/data/data/com.termux/files/home/waix/bin/drive-backup.sh', 'w') as f:
    f.write(content)
print('drive-backup.sh parcheado')
