ETL Laser Alarm Patch v2.3 - Secure Store Release

Apply over stable v2.1 or v2.2.3 DB Profile baseline.

Files included:
- core/secure_store.py          NEW central encrypted JSON wrapper
- core/config_manager.py        UPDATED db_config encryption/migration
- core/db_profile_manager.py    UPDATED DB profiles encrypted with secure_store
- core/user_manager.py          UPDATED users.enc secure_store migration/fallback
- ui/settings.py                UPDATED Database Profile UI + patch history
- tools/secure_store_recovery.py OPTIONAL recovery/export utility

Security behavior:
1. config/db_config.json is migrated to config/db_config.enc on first load.
2. config/db_profiles.enc is stored through secure_store.
3. config/users.enc is stored through secure_store; existing legacy users.enc is auto-migrated when readable.
4. A local master key is created at config/secure_store.key.
5. If config/secure_store.key is lost, encrypted files cannot be decrypted. Back up this key securely.
6. Encrypted files include HMAC integrity check. Manual tampering is detected.

Recovery key:
- Backup config/secure_store.key to a secure offline admin location.
- Do not share this key with operators.
- Do not store the key in email/chat.

Version history:
Version 2.3 - Secure Store Release
- Added custom wrapper encrypted store.
- Added recoverable master key file.
- Added db_config encrypted migration.
- Added encrypted DB profile storage.
- Added secure users.enc migration/fallback.
- Added recovery utility.
