with open('/data/data/com.termux/files/home/waix/bin/waix-api.py') as f:
    lines = f.readlines()

for i, l in enumerate(lines):
    if 'do_GET' in l or 'ui-version' in l:
        print(f'{i+1}: {l}', end='')
