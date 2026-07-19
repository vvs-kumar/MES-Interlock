import json
import os
from .logger import logger, log_error
from .secure_store import migrate_plain_json, save_encrypted_json

ROOT = os.path.dirname(os.path.dirname(__file__))
CONFIG_DIR = os.path.join(ROOT, 'config')
DB_CONFIG = os.path.join(CONFIG_DIR, 'db_config.json')
DB_CONFIG_ENC = os.path.join(CONFIG_DIR, 'db_config.enc')
STAGE_CONFIG = os.path.join(CONFIG_DIR, 'stage_settings.json')

def default_db_config():
    return {
        'driver': 'ODBC Driver 18 for SQL Server',
        'server': 'localhost',
        'database': 'ADAYAR_ETL',
        'uid': 'vvs',
        'pwd': '75321',
        'encrypt': 'yes',
        'trust_cert': 'yes',
        'poll_seconds': 10,
        'top_rows': 1000,
        'lookback_hours': 24
    }

def save_json(path, data):
    try:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if os.path.abspath(path) == os.path.abspath(DB_CONFIG):
            ok = save_encrypted_json(DB_CONFIG_ENC, data, purpose='db_config')
            sanitized = {k: ('***ENCRYPTED***' if k == 'pwd' else v) for k, v in data.items()}
            sanitized['_secure_store'] = 'Actual DB configuration is stored in db_config.enc. Do not edit this pointer file for password recovery.'
            with open(DB_CONFIG, 'w', encoding='utf-8') as f:
                json.dump(sanitized, f, indent=4)
            logger.info('Saved encrypted DB config')
            return ok
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4)
        logger.info('Saved %s', path)
        return True
    except Exception as e:
        log_error(f'save_json failed {path}: {e}')
        return False

def load_json(path, default):
    try:
        if not os.path.exists(path):
            save_json(path, default)
            return default
        with open(path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        log_error(f'load_json failed {path}: {e}')
        return default

def load_db_config():
    default = default_db_config()
    try:
        data = migrate_plain_json(DB_CONFIG, DB_CONFIG_ENC, default=default, keep_plain_backup=True, purpose='db_config') or default
        for k, v in default.items():
            data.setdefault(k, v)
        return data
    except Exception as e:
        log_error(f'load_db_config secure failed: {e}')
        return default

def save_db_config(data):
    return save_json(DB_CONFIG, data)

def load_stage_settings():
    return load_json(STAGE_CONFIG, {'warning_percent': 90, 'critical_requires_admin': True, 'stations': {}})
