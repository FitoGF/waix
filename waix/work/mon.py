import os, re, py_compile, subprocess

api_path = os.path.expanduser('~/waix/bin/waix-api.py')
with open(api_path, 'r', encoding='utf-8') as f:
    src = f.read()

self_check_code = '''def self_check():
    fails = []
    for p in [os.path.expanduser('~/waix/bin/waix-api.py'), os.path.expanduser('~/waix/bin/colmena.py')]:
        try:
            py_compile.compile(p, doraise=True)
        except Exception as e:
            fails.append(f"{os.path.basename(p)}: {e}")
    html_path = os.path.expanduser('~/waix/www/index.html')
    if os.path.exists(html_path):
        try:
            with open(html_path, 'r', encoding='utf-8') as hf:
                html = hf.read()
            for req in ['type="file"', 'loadHistory', '/api/chat']:
                if req not in html:
                    fails.append(f"index.html falta {req}")
            scripts = re.findall(r'<script[^>]*>([\s\S]*?)</script>', html, re.I)
            c_js = os.path.expanduser('~/waix/work/check.js')
            with open(c_js, 'w', encoding='utf-8') as cf:
                cf.write("\n".join(scripts))
            res = subprocess.run(['node', '--check', c_js], capture_output=True, text=True, timeout=5)
            if res.returncode != 0:
                fails.append(f"node --check: {res.stderr[:120]}")
        except Exception as e:
            fails.append(f"html check: {e}")
    else:
        fails.append("no index.html")
    return fails
'''

if 'def self_check():' not in src:
    pos = src.find('COLMENA_JOBS = [0]')
    if pos != -1:
        src = src[:pos] + self_check_code + '\n\n' + src[pos:]
    else:
        src = self_check_code + '\n\n' + src

old_hook = '    hist_add("waix", reply)'
new_hook = '''    # anti-volcado
    def _trunc_block(m):
        lines = m.group(1).split('\n')
        if len(lines) > 25:
            return "```\n[código omitido, ver Backstage]\n```"
        return m.group(0)
    if reply:
        reply = re.sub(r"```([\s\S]*?)```", _trunc_block, reply)

    if any(k in " ".join(notes) for k in ["modificarse", "ejecutar"]):
        chk_fails = self_check()
        if chk_fails:
            msg = ", ".join(chk_fails)
            ev("monitor", "FALLÓ: " + msg)
            reply = (reply or "") + f"\n\n⚠️ Monitor: la verificación falló: {msg}"
        else:
            ev("monitor", "verificación OK")

    hist_add("waix", reply)'''

if old_hook in src:
    src = src.replace(old_hook, new_hook, 1)

with open(api_path, 'w', encoding='utf-8') as f:
    f.write(src)

py_compile.compile(api_path, doraise=True)
print("OK_MONITOR_PATCH")
