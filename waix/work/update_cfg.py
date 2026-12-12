with open('/data/data/com.termux/files/home/waix/www/index.html', 'r', encoding='utf-8') as f:
    html = f.read()

modal_target = '<label style="font-size:14px; color:var(--text);">Velocidad de voz:'
if modal_target in html and 'cfgAudio' not in html:
    audio_cfg_html = '''<label style="font-size:14px; color:var(--text);">Modo de Voz (Hablar):
<select id="cfgAudio" style="width:100%; margin-top:4px; margin-bottom:12px; padding:8px; background:var(--bg); color:var(--text); border:1px solid var(--border); border-radius:6px;">
  <option value="breve">Breve (Resumido)</option>
  <option value="detallado">Detallado (Completo)</option>
</select></label>
'''
    html = html.replace(modal_target, audio_cfg_html + modal_target, 1)

old_fetch = 'body: JSON.stringify({text: text, voice: voice, rate: rate, play: true})'
new_fetch = 'body: JSON.stringify({text: text, voice: voice, rate: rate, play: true, mode: (document.getElementById("cfgAudio")?.value || localStorage.getItem("waix_audio") || "breve"), lang: (localStorage.getItem("waix_lang") || "es-MX")})'
if old_fetch in html:
    html = html.replace(old_fetch, new_fetch, 1)

open_target = 'document.getElementById("cfgVoice").value = localStorage.getItem("waix_voice") || "es-MX-JorgeNeural";'
open_add = '\n  document.getElementById("cfgAudio").value = localStorage.getItem("waix_audio") || "breve";'
if open_target in html and 'cfgAudio' not in html.split('openConfigModal')[1].split('}')[0]:
    html = html.replace(open_target, open_target + open_add, 1)

save_target = 'localStorage.setItem("waix_voice", document.getElementById("cfgVoice").value);'
save_add = '\n  localStorage.setItem("waix_audio", document.getElementById("cfgAudio").value);'
if save_target in html and 'waix_audio' not in html.split('saveConfig')[1].split('}')[0]:
    html = html.replace(save_target, save_target + save_add, 1)

with open('/data/data/com.termux/files/home/waix/www/index.html', 'w', encoding='utf-8') as f:
    f.write(html)
print('index.html modificado')
