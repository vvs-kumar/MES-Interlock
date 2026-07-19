import os
from .config_manager import load_db_config
from .secure_store import load_encrypted_json, save_encrypted_json
from .logger import log_error

ROOT = os.path.dirname(os.path.dirname(__file__))
PROFILE_FILE = os.path.join(ROOT, 'config', 'db_profiles.enc')
PROFILE_FIELDS = ['driver','server','database','uid','pwd','encrypt','trust_cert','poll_seconds','top_rows','lookback_hours']

def normalize_config(cfg):
    out = {}
    for k in PROFILE_FIELDS:
        v = cfg.get(k, '')
        if k in ('poll_seconds', 'top_rows', 'lookback_hours'):
            try:
                v = int(v)
            except Exception:
                v = 24 if k == 'lookback_hours' else 1000 if k == 'top_rows' else 10
        out[k] = v
    if not out.get('driver'): out['driver'] = 'ODBC Driver 18 for SQL Server'
    if not out.get('database'): out['database'] = 'ADAYAR_ETL'
    if not out.get('encrypt'): out['encrypt'] = 'yes'
    if not out.get('trust_cert'): out['trust_cert'] = 'yes'
    if not out.get('lookback_hours'): out['lookback_hours'] = 24
    if not out.get('poll_seconds'): out['poll_seconds'] = 10
    if not out.get('top_rows'): out['top_rows'] = 1000
    return out

def default_profile_name(cfg):
    uid = str(cfg.get('uid','')).strip() or 'User'
    server = str(cfg.get('server','')).strip() or 'Server'
    return f'{uid}@{server}'

class DBProfileManager:
    def __init__(self):
        os.makedirs(os.path.dirname(PROFILE_FILE), exist_ok=True)
        self.data = self.load()

    def default_data(self):
        cfg = normalize_config(load_db_config())
        name = default_profile_name(cfg)
        return {'active_profile': name, 'profiles': {name: cfg}}

    def load(self):
        try:
            data = load_encrypted_json(PROFILE_FILE, default=self.default_data())
            if 'profiles' not in data:
                data = self.default_data()
            for name, cfg in list(data.get('profiles', {}).items()):
                data['profiles'][name] = normalize_config(cfg)
            if not data.get('active_profile') and data.get('profiles'):
                data['active_profile'] = sorted(data['profiles'].keys())[0]
            self.save(data)
            return data
        except Exception as e:
            log_error(f'DBProfileManager load failed: {e}')
            return self.default_data()

    def save(self, data=None):
        return save_encrypted_json(PROFILE_FILE, data or self.data, purpose='db_profiles')

    def profile_names(self):
        return sorted(self.data.get('profiles', {}).keys())

    def active_profile(self):
        return self.data.get('active_profile', '')

    def get_profile(self, name):
        return self.data.get('profiles', {}).get(name)

    def set_active(self, name):
        if name in self.data.get('profiles', {}):
            self.data['active_profile'] = name
            self.save()
            return True
        return False

    def add_or_update_profile(self, name, cfg):
        cfg = normalize_config(cfg)
        name = (name or '').strip() or default_profile_name(cfg)
        self.data.setdefault('profiles', {})[name] = cfg
        self.data['active_profile'] = name
        self.save()
        return True, f'Profile saved: {name}', name

    def delete_profile(self, name):
        name = (name or '').strip()
        profiles = self.data.setdefault('profiles', {})
        if name not in profiles:
            return False, 'Profile not found'
        if len(profiles) <= 1:
            return False, 'At least one profile is required'
        del profiles[name]
        if self.data.get('active_profile') == name:
            self.data['active_profile'] = sorted(profiles.keys())[0]
        self.save()
        return True, 'Profile deleted'
