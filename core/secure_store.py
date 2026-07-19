import os
import json
import base64
import hashlib
import hmac
import secrets
from .logger import log_error, logger

ROOT = os.path.dirname(os.path.dirname(__file__))
CONFIG_DIR = os.path.join(ROOT, 'config')
KEY_FILE = os.path.join(CONFIG_DIR, 'secure_store.key')
MAGIC = 'ETL_SECURE_STORE_V1'
PBKDF2_ROUNDS = 240000

class SecureStoreError(Exception):
    pass

def _b64e(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode('ascii')

def _b64d(text: str) -> bytes:
    return base64.urlsafe_b64decode(text.encode('ascii'))

def get_or_create_master_key():
    os.makedirs(CONFIG_DIR, exist_ok=True)
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, 'r', encoding='utf-8') as f:
            key = f.read().strip()
        if key:
            return key
    key = _b64e(secrets.token_bytes(32))
    with open(KEY_FILE, 'w', encoding='utf-8') as f:
        f.write(key)
    try:
        os.chmod(KEY_FILE, 0o600)
    except Exception:
        pass
    logger.warning('Created secure store recovery key at %s. Back it up securely.', KEY_FILE)
    return key

def _derive_key(master_key: str, salt: bytes) -> bytes:
    return hashlib.pbkdf2_hmac('sha256', master_key.encode('utf-8'), salt, PBKDF2_ROUNDS, dklen=32)

def _stream(key: bytes, nonce: bytes, n: int) -> bytes:
    out = b''
    counter = 0
    while len(out) < n:
        out += hashlib.sha256(key + nonce + counter.to_bytes(8, 'big')).digest()
        counter += 1
    return out[:n]

def encrypt_bytes(raw: bytes, purpose: str = 'json') -> dict:
    master = get_or_create_master_key()
    salt = secrets.token_bytes(16)
    nonce = secrets.token_bytes(16)
    key = _derive_key(master, salt)
    ks = _stream(key, nonce, len(raw))
    cipher = bytes(a ^ b for a, b in zip(raw, ks))
    obj = {
        'magic': MAGIC,
        'purpose': purpose,
        'rounds': PBKDF2_ROUNDS,
        'salt': _b64e(salt),
        'nonce': _b64e(nonce),
        'payload': _b64e(cipher),
    }
    mac_input = '|'.join([obj['magic'], obj['purpose'], str(obj['rounds']), obj['salt'], obj['nonce'], obj['payload']]).encode('utf-8')
    obj['hmac'] = _b64e(hmac.new(key, mac_input, hashlib.sha256).digest())
    return obj

def decrypt_bytes(obj: dict) -> bytes:
    if not isinstance(obj, dict) or obj.get('magic') != MAGIC:
        raise SecureStoreError('Invalid secure store format')
    master = get_or_create_master_key()
    salt = _b64d(obj['salt'])
    nonce = _b64d(obj['nonce'])
    cipher = _b64d(obj['payload'])
    key = _derive_key(master, salt)
    mac_input = '|'.join([obj['magic'], obj.get('purpose', 'json'), str(obj.get('rounds', PBKDF2_ROUNDS)), obj['salt'], obj['nonce'], obj['payload']]).encode('utf-8')
    actual = _b64d(obj.get('hmac', ''))
    expected = hmac.new(key, mac_input, hashlib.sha256).digest()
    if not hmac.compare_digest(expected, actual):
        raise SecureStoreError('Integrity check failed. Wrong key or tampered file.')
    ks = _stream(key, nonce, len(cipher))
    return bytes(a ^ b for a, b in zip(cipher, ks))

def save_encrypted_json(path: str, data: dict, purpose: str = 'json') -> bool:
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        raw = json.dumps(data, indent=2, default=str).encode('utf-8')
        obj = encrypt_bytes(raw, purpose=purpose)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(obj, f, indent=2)
        return True
    except Exception as e:
        log_error(f'save_encrypted_json failed for {path}: {e}')
        return False

def load_encrypted_json(path: str, default=None):
    if not os.path.exists(path):
        if default is not None:
            save_encrypted_json(path, default)
            return default
        raise SecureStoreError(f'Missing encrypted file: {path}')
    try:
        with open(path, 'r', encoding='utf-8') as f:
            obj = json.load(f)
        raw = decrypt_bytes(obj)
        return json.loads(raw.decode('utf-8'))
    except Exception as e:
        log_error(f'load_encrypted_json failed for {path}: {e}')
        if default is not None:
            return default
        raise

def migrate_plain_json(plain_path: str, enc_path: str, default=None, keep_plain_backup=True, purpose='json'):
    if os.path.exists(enc_path):
        return load_encrypted_json(enc_path, default=default)
    if os.path.exists(plain_path):
        try:
            with open(plain_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            # If the previous failed patch wrote a pointer/sanitized file, merge with defaults.
            if isinstance(data, dict) and data.get('_secure_store') and default:
                clean = dict(default)
                for k, v in data.items():
                    if k not in ('pwd', '_secure_store'):
                        clean[k] = v
                data = clean
        except Exception:
            data = default if default is not None else {}
        save_encrypted_json(enc_path, data, purpose=purpose)
        if keep_plain_backup:
            bak = plain_path + '.migrated.bak'
            if os.path.exists(plain_path) and not os.path.exists(bak):
                try:
                    os.replace(plain_path, bak)
                except Exception:
                    pass
        return data
    if default is not None:
        save_encrypted_json(enc_path, default, purpose=purpose)
        return default
    return None

def recovery_info():
    return {'key_file': KEY_FILE, 'message': 'Back up this key securely.'}
