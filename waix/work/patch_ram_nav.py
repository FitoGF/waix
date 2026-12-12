import os

# 1. Parchear ram.sh
ram_path = os.path.expanduser('~/waix/bin/ram.sh')
with open(ram_path, 'r', encoding='utf-8') as f:
    content = f.read()

content = content.replace('LAST_TS=$(cat "$LAST_FILE")', 'LAST_TS=$(cut -d. -f1 "$LAST_FILE")')
with open(ram_path, 'w', encoding='utf-8') as f:
    f.write(content)
print('ram.sh actualizado')
