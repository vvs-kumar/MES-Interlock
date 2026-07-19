ETL Laser Alarm Patch v2.3 FIXED - Secure Store, SettingsWindow Restore

Apply over the current application folder. This patch fixes:
1. ui.settings import error: SettingsWindow class is fully restored.
2. secure_store.key missing: the key is auto-created at config/secure_store.key on first secure-store access.
3. db_config is migrated to encrypted config/db_config.enc while keeping a safe pointer db_config.json.
4. db_profiles.enc uses the secure store.
5. users.enc uses the secure store and can migrate legacy users.enc if readable.

Files included:
- core/secure_store.py
- core/config_manager.py
- core/db_profile_manager.py
- core/user_manager.py
- ui/settings.py
- tools/secure_store_recovery.py

Important recovery note:
After first successful run, immediately back up:
config/secure_store.key
Without this key, encrypted files cannot be recovered.

This patch keeps release version as v2.3 Secure Store Release and appends a v2.3 FIXED entry in the System tab.
