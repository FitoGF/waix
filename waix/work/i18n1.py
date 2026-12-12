import os

path = os.path.expanduser('~/waix/www/index.html')
with open(path, 'r', encoding='utf-8') as f:
    html = f.read()

replacements = [
    ('onclick="openConfigModal()">⚙️ Config</button>', 'onclick="openConfigModal()" data-i18n="config">⚙️ Config</button>'),
    ('onclick="location.reload()">🔄 Recargar</button>', 'onclick="location.reload()" data-i18n="reload">🔄 Recargar</button>'),
    ('id="btnBs" onclick="toggleBackstage()">🎭 Backstage</button>', 'id="btnBs" onclick="toggleBackstage()" data-i18n="backstage">🎭 Backstage</button>'),
    ('id="chipHive" onclick="toggleHive()">🐝 Colmena</button>', 'id="chipHive" onclick="toggleHive()" data-i18n="hive">🐝 Colmena</button>'),
    ('onclick="clearChat()">🧹 Limpiar chat</button>', 'onclick="clearChat()" data-i18n="clear">🧹 Limpiar chat</button>'),
    ('onclick="openHistory()">📜 Historial</button>', 'onclick="openHistory()" data-i18n="history">📜 Historial</button>'),
    ('onclick="speakLastMessage()">🗣️ Hablar</button>', 'onclick="speakLastMessage()" data-i18n="speak">🗣️ Hablar</button>')
]

for old, new in replacements:
    if old in html:
        html = html.replace(old, new, 1)

with open(path, 'w', encoding='utf-8') as f:
    f.write(html)
print("OK")
