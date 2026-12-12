with open('/data/data/com.termux/files/home/waix/www/index.html') as f:
    content = f.read()
print('Largo index.html:', len(content))
import re
audio_renders = re.findall(r'<audio.*?>', content)
print('Tags audio encontrados:', len(audio_renders))
for a in audio_renders:
    print(a)
