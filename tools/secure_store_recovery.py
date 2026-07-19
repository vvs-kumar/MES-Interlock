import os, sys
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from core.secure_store import KEY_FILE, load_encrypted_json
print('Secure store recovery key file:')
print(KEY_FILE)
print('\nBack up this key securely. Without it, .enc files cannot be recovered.\n')
for rel in ['config/db_config.enc','config/db_profiles.enc','config/users.enc']:
    path=os.path.join(ROOT, rel)
    print('Checking', rel)
    if os.path.exists(path):
        try:
            data=load_encrypted_json(path)
            print('  OK, keys:', list(data.keys()) if isinstance(data,dict) else type(data))
        except Exception as e:
            print('  FAILED:', e)
    else:
        print('  Missing')
