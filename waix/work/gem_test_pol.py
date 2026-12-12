import tomllib, json, subprocess, sys
r = tomllib.load(open(sys.argv[1], "rb"))["rule"]
pats = [(x["toolName"], x["argsPattern"]) for x in r]
casos = [("run_shell_command", c) for c in [
 "kill 123", "kill -15 123", "kill -9 123 456", "kill -TERM 123", "kill -1", "kill -9 -1", "kill %1", "kill -HUP 12", "kill 12abc", "kill -KILL 77", "xargs kill", "kill -s 9 12",
 "sed -i '/^test$/d' ~/.waix/equipo/canal.md", "echo x > ~/.waix/equipo/canal.md", "echo x >> ~/.waix/equipo/canal.md", "cp -p ~/.waix/equipo/canal.md ~/.waix/equipo/canal.md.bak-g1", "cp x ~/.waix/equipo/canal.md", "tee -a ~/.waix/entrenamiento/para_mentor.md", "ls 2>&1 > /tmp/a", "grep x canal.md > /tmp/y",
 "cd ~/waix/bin && python -c \"import consulta; print('consulta OK')\"", "python -c \"import sys; print(sys.path)\"",
 "rm -rf x", "cd ~/waix && rm a", "ls ~/waix/work", "python ~/waix/bin/retencion_eval.py --rapido", "ps -ef | grep reposo",
 "kill 12345", "kill -9 12345", "kill $(cat p)", "pkill -f reposo", "pgrep -x x", "pip install x", "git push origin main",
 "git add -A", "git add bin/x.py", "cat >> ~/.waix/equipo/canal.md <<'EOF'\nhola\nEOF", "cat ~/.waix/ayuda_enlace.txt", "cat ~/.bashrc",
 "find . -name '*.pyc' -delete", "tail -50 ~/waix/work/entrenar.log", "echo perform", "npm i -g x", "cp a.py a.py.bak && sed -i s/a/b/ a.py",
 "grep -rn armar ~/waix/work/proyecto_bases_3d", "su -c id", "apt install x", "ls\nrm x"]]
casos += [("write_file", "/data/data/com.termux/files/home/.waix/equipo/canal.md"), ("write_file", "/data/data/com.termux/files/home/waix/work/proyecto_bases_3d/b4.py"),
          ("read_file", "/data/data/com.termux/files/home/.waix/ayuda_enlace.txt"), ("replace", "/data/data/com.termux/files/home/waix/bin/reposo.py")]
js = "const P=%s, C=%s; for (const [t,c] of C){ const k=t==='run_shell_command'?'command':'file_path'; const a=JSON.stringify({[k]:c}); const d=P.filter(([n,p])=>(n==='*'||n===t||(Array.isArray(n)&&n.includes(t)))&&new RegExp(p).test(a)); console.log(d.length?'DENY ':'ok   ', t, JSON.stringify(c)); }" % (json.dumps(pats), json.dumps(casos))
print(subprocess.run(["node", "-e", js], capture_output=True, text=True).stdout or "err")
