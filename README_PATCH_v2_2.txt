ETL Laser Alarm Patch v2.2 - Encrypted Database Profiles

Changes:
- Added Database Profile dropdown (Home/Site/Production/etc.).
- Profiles stored in encrypted db_profiles.enc.
- Added Add Profile, Update Profile, Delete Profile.
- Last selected profile remembered.
- Automatic DB field population from selected profile.
- Active profile saved and reloaded on startup.
- Patch history updated through v2.2.

Files to add/update:
core/db_profile_manager.py
ui/settings.py
core/db.py
config/db_profiles.enc
