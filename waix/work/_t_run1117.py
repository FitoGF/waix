import sys,os,time,subprocess
os.chdir(os.path.expanduser("~/waix/work/_huerf1117"))
sys.path.insert(0,os.path.expanduser("~/waix/bin"))
import proyectos as P
t=time.time()
print(P._run(["python","-c","import subprocess,sys;subprocess.run([sys.executable,'lento.py'],timeout=60)"], ".", 3), round(time.time()-t,1))
time.sleep(1)
print("huerfanos:", [l for l in subprocess.run(["ps","-eo","pid,ppid,args"],capture_output=True,text=True).stdout.splitlines() if l.strip().endswith("lento.py")])
print(P._run(["python","-c","print(1+1)"], ".", 5))
print(P._run(["python","-c","import sys;sys.stderr.write('x'*10);sys.exit(3)"], ".", 5))
