with open('/data/data/com.termux/files/home/waix/bin/vault.py', 'r') as f:
    code = f.read()

status_func = """
def status():
    global _cipher, _last_used
    existe = os.path.exists(CHECK_PATH)
    unlocked = False
    if _cipher is not None:
        if time.time() - _last_used <= TIMEOUT:
            unlocked = True
        else:
            lock()
    return {"existe": existe, "unlocked": unlocked}
"""

if "def status()" not in code:
    code += "\n" + status_func
    with open('/data/data/com.termux/files/home/waix/bin/vault.py', 'w') as f:
        f.write(code)
    print("status agregado a vault.py")
else:
    print("status ya existe")
