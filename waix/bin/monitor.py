import os, re, subprocess, py_compile

def self_check():
    fails = []
    base = os.path.expanduser("~/waix")
    for pyf in ["bin/waix-api.py", "bin/colmena.py"]:
        fp = os.path.join(base, pyf)
        try:
            py_compile.compile(fp, doraise=True)
        except Exception as e:
            fails.append(f"{pyf}: {e}")

    hpath = os.path.join(base, "www/index.html")
    try:
        with open(hpath, "r", encoding="utf-8") as f:
            html = f.read()
        for req in ['type="file"', "loadHistory", "/api/chat"]:
            if req not in html:
                fails.append(f"index.html falta {req}")
        scripts = re.findall(r'<script[^>]*>([\s\S]*?)</script>', html)
        check_js = os.path.join(base, "work/check.js")
        with open(check_js, "w", encoding="utf-8") as jf:
            jf.write("\n".join(scripts))
        r = subprocess.run(["node", "--check", check_js], capture_output=True, text=True, timeout=5)
        if r.returncode != 0:
            fails.append(f"node --check error: {r.stderr[:120]}")
    except Exception as e:
        fails.append(f"html check: {e}")
    return fails

def clean_reply(r):
    if not isinstance(r, str):
        return r
    def repl(m):
        return "```\n[código omitido, ver Backstage]\n```" if len(m.group(1).splitlines()) > 25 else m.group(0)
    return re.sub(r'```([\s\S]* ?)```', repl, r)
