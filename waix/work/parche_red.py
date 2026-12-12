import re,shutil,os
H=os.path.expanduser('~')
ix=H+'/waix/www/index.html'
shutil.copy(ix, ix+'.bak-grok-red1205')
t=open(ix).read()
if 'grok_red.js' not in t:
    i=t.rfind('</body>'); t=t[:i]+'<script src="/grok_red.js?v=1"></script>\n'+t[i:]; open(ix,'w').write(t)
m=H+'/waix/apk-src/app/src/main/java/com/waix/body/MainActivity.java'
shutil.copy(m, m+'.bak-grok-red1205')
s=open(m).read()
if 'trafico()' not in s:
    s=s.replace('public String version() { return "1.17"; }','public String version() { return "1.18"; }\n        /** 05/12 FitoGF: indicador de bajada/subida en la barra. */\n        @JavascriptInterface public String trafico() { return android.net.TrafficStats.getTotalRxBytes()+","+android.net.TrafficStats.getTotalTxBytes()+","+android.os.SystemClock.elapsedRealtime(); }',1)
    open(m,'w').write(s)
g=H+'/waix/apk-src/app/build.gradle'
shutil.copy(g, g+'.bak-grok-red1205')
b=open(g).read().replace('versionCode 24','versionCode 25').replace('versionName "1.17-instalar"','versionName "1.18-red"')
open(g,'w').write(b)
print('ok', 'trafico()' in open(m).read(), 'versionCode 25' in open(g).read())
