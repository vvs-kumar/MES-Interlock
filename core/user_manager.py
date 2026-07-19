import os, base64, hashlib, hmac, json
from .logger import log_error, logger
from .secure_store import load_encrypted_json, save_encrypted_json

ROOT = os.path.dirname(os.path.dirname(__file__))
USER_FILE = os.path.join(ROOT, 'config', 'users.enc')
ADMIN_EMP_ID = 'vvs'
ADMIN_USER = ADMIN_EMP_ID
ADMIN_NAME = 'VVS'
ADMIN_PASSWORD = 'Vvs1811'
ROLES = ['view', 'edit', 'admin']

def _legacy_derive(password, salt):
    return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 200000, dklen=32)

def _legacy_stream(key, n):
    out=b''; counter=0
    while len(out)<n:
        out += hashlib.sha256(key + counter.to_bytes(8,'big')).digest(); counter += 1
    return out[:n]

def _legacy_decrypt(text):
    blob=base64.b64decode(text.encode('ascii'))
    salt, mac, cipher = blob[:16], blob[16:48], blob[48:]
    key=_legacy_derive(ADMIN_PASSWORD, salt)
    if not hmac.compare_digest(mac, hmac.new(key, salt+cipher, hashlib.sha256).digest()):
        raise ValueError('Legacy users integrity check failed')
    ks=_legacy_stream(key, len(cipher))
    raw=bytes(a^b for a,b in zip(cipher,ks))
    return json.loads(raw.decode('utf-8'))

class UserManager:
    def __init__(self):
        os.makedirs(os.path.dirname(USER_FILE), exist_ok=True)
        self.users = self.load_users()

    def load_users(self):
        default={'users': {}}
        try:
            if not os.path.exists(USER_FILE):
                self.save_users(default)
                return default
            try:
                data = load_encrypted_json(USER_FILE, default=None)
            except Exception:
                with open(USER_FILE,'r',encoding='utf-8') as f:
                    text=f.read().strip()
                data = _legacy_decrypt(text)
                logger.info('Migrated legacy users.enc into secure store format')
                self.save_users(data)
            changed=False
            for emp_id, rec in data.get('users',{}).items():
                if 'name' not in rec:
                    rec['name']=emp_id; changed=True
            if changed:
                self.save_users(data)
            return data
        except Exception as e:
            log_error(f'Failed to load users: {e}')
            return default

    def save_users(self, data=None):
        try:
            data = data or self.users
            ok = save_encrypted_json(USER_FILE, data, purpose='users')
            if ok: logger.info('Secure users saved')
            return ok
        except Exception as e:
            log_error(f'Failed to save users: {e}')
            return False

    def hash_password(self, password, salt=None):
        salt = salt or os.urandom(16)
        digest = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 150000)
        return base64.b64encode(salt+digest).decode('ascii')

    def verify_password(self, password, stored):
        try:
            blob=base64.b64decode(stored.encode('ascii'))
            salt,digest=blob[:16],blob[16:]
            check=hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, 150000)
            return hmac.compare_digest(digest, check)
        except Exception:
            return False

    def authenticate(self, emp_id, password):
        emp_id=emp_id.strip()
        if emp_id == ADMIN_EMP_ID and password == ADMIN_PASSWORD:
            return True, {'emp_id': ADMIN_EMP_ID, 'name': ADMIN_NAME, 'role': 'admin'}
        rec=self.users.get('users',{}).get(emp_id)
        if rec and self.verify_password(password, rec.get('password','')):
            return True, {'emp_id': emp_id, 'name': rec.get('name', emp_id), 'role': rec.get('role','view')}
        return False, None

    def authenticate_clear(self, emp_id, password):
        ok, rec = self.authenticate(emp_id, password)
        if ok and rec.get('role') in ('edit','admin'):
            return True, rec
        return False, None

    def authenticate_password_for_clear(self, password):
        return False, None

    def add_user(self, emp_id, name, password, role='view'):
        if role not in ROLES: role='view'
        emp_id=emp_id.strip(); name=name.strip()
        if not emp_id or emp_id == ADMIN_EMP_ID:
            return False, 'Invalid or protected Emp ID'
        if not name:
            return False, 'Name is required'
        self.users.setdefault('users',{})[emp_id]={'name': name, 'password': self.hash_password(password), 'role': role}
        self.save_users()
        return True, 'User saved'

    def delete_user(self, emp_id):
        emp_id=emp_id.strip()
        if emp_id == ADMIN_EMP_ID:
            return False, 'Built-in admin cannot be deleted'
        self.users.setdefault('users',{}).pop(emp_id, None)
        self.save_users()
        return True, 'User deleted'

    def list_users(self):
        return [(emp_id, rec.get('name', emp_id), rec.get('role','view')) for emp_id,rec in sorted(self.users.get('users',{}).items())]
