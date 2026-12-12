with open('/data/data/com.termux/files/home/waix/www/index.html') as f:
    lines = f.readlines()
print(f'Total lines: {len(lines)}')
for i, l in enumerate(lines[20:70], 21):
    print(f'{i}: {l}', end='')
