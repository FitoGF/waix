with open('/data/data/com.termux/files/home/waix/bin/navegador.py') as f:
    lines = f.readlines()
for i, l in enumerate(lines, 1):
    print(f"{i:3d}: {l}", end="")
