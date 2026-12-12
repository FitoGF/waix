import os
import json
import time
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives.kdf.scrypt import Scrypt

VAULT_DIR = os.path.expanduser('~/.waix/vault')
SALT_PATH = os.path.join(VAULT_DIR, 'salt')
CHECK_PATH = os.path.join(VAULT_DIR, 'check.bin')
DATA_PATH = os.path.join(VAULT_DIR, 'data.enc')

_cipher = None
_last_used = 0
TIMEOUT = 300

def _derive_key(pin: str, salt: bytes) -> bytes:
    kdf = Scrypt(salt=salt, length=32, n=2**14, r=8, p=1)
    key = kdf.derive(pin.encode('utf-8'))
    return base64.urlsafe_b64encode(key)

def unlock(pin: str) -> bool:
    global _cipher, _last_used
    os.makedirs(VAULT_DIR, mode=0o700, exist_ok=True)
    
    if not os.path.exists(SALT_PATH):
        salt = os.urandom(16)
        with open(SALT_PATH, 'wb') as f:
            f.write(salt)
        key = _derive_key(pin, salt)
        _cipher = Fernet(key)
        _last_used = time.time()
        
        # Crear check.bin y data vacío cifrado
        check_token = _cipher.encrypt(b'OK')
        with open(CHECK_PATH, 'wb') as f:
            f.write(check_token)
        _save_data({})
        return True
    
    with open(SALT_PATH, 'rb') as f:
        salt = f.read()
    
    key = _derive_key(pin, salt)
    candidate_cipher = Fernet(key)
    
    try:
        with open(CHECK_PATH, 'rb') as f:
            check_token = f.read()
        decrypted = candidate_cipher.decrypt(check_token)
        if decrypted == b'OK':
            _cipher = candidate_cipher
            _last_used = time.time()
            return True
    except Exception:
        pass
    return False

def lock():
    global _cipher
    _cipher = None

def _check_auth():
    global _cipher, _last_used
    if not _cipher:
        raise PermissionError('Vault is locked')
    if time.time() - _last_used > TIMEOUT:
        lock()
        raise PermissionError('Vault auto-locked due to timeout')
    _last_used = time.time()

def _load_data() -> dict:
    _check_auth()
    if not os.path.exists(DATA_PATH):
        return {}
    with open(DATA_PATH, 'rb') as f:
        encrypted = f.read()
    if not encrypted:
        return {}
    decrypted = _cipher.decrypt(encrypted)
    return json.loads(decrypted.decode('utf-8'))

def _save_data(data: dict):
    _check_auth()
    json_bytes = json.dumps(data).encode('utf-8')
    encrypted = _cipher.encrypt(json_bytes)
    with open(DATA_PATH, 'wb') as f:
        f.write(encrypted)

def add(tipo: str, label: str, campos: dict) -> str:
    data = _load_data()
    item_id = str(int(time.time() * 1000))
    data[item_id] = {
        'id': item_id,
        'tipo': tipo,
        'label': label,
        'campos': campos
    }
    _save_data(data)
    return item_id

def list_masked() -> list:
    data = _load_data()
    result = []
    for item_id, item in data.items():
        tipo = item['tipo']
        label = item['label']
        campos = item['campos']
        
        masked_campos = {}
        for k, v in campos.items():
            sval = str(v)
            k_lower = k.lower()
            if 'tarjeta' in k_lower or 'numero' in k_lower or 'card' in k_lower:
                masked_campos[k] = '*' * max(0, len(sval) - 4) + sval[-4:]
            elif 'user' in k_lower or 'usuario' in k_lower or 'email' in k_lower:
                if '@' in sval:
                    user_part, domain = sval.split('@', 1)
                    masked_campos[k] = (user_part[:2] + '***@' + domain) if len(user_part) > 2 else ('***@' + domain)
                else:
                    masked_campos[k] = (sval[:2] + '***' + sval[-1:]) if len(sval) > 3 else '***'
            else:
                masked_campos[k] = '***'
        
        result.append({
            'id': item_id,
            'tipo': tipo,
            'label': label,
            'masked': masked_campos
        })
    return result

def get(item_id: str) -> dict:
    data = _load_data()
    return data.get(item_id)

def delete(item_id: str):
    data = _load_data()
    if item_id in data:
        del data[item_id]
        _save_data(data)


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
