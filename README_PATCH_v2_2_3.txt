ETL Laser Alarm Patch v2.2.3 - Database Profiles from stable v2.1 baseline

Apply this patch after reverting/using the stable v2.1 application.

Files included:
- core/db_profile_manager.py   NEW
- ui/settings.py               REPLACE

What this patch adds:
1. Settings > DATABASE now has a Database Profile section.
2. Admin can select a DB profile from a dropdown.
3. Admin can LOAD SELECTED PROFILE.
4. Admin can ADD PROFILE from current DB field values.
5. Admin can UPDATE PROFILE using current DB field values.
6. Admin can DELETE PROFILE.
7. Profiles are encrypted and stored in config/db_profiles.enc.
8. First run automatically creates a profile from current config/db_config.json.
9. If the profile name field is empty, ADD PROFILE auto-creates the profile name using uid@server.
10. SAVE SETTINGS updates db_config.json and also saves the selected active profile.
11. PROCESS FLOW, USER MANAGEMENT, THEME, ALARM SOUND, MACHINES, and SYSTEM tabs are preserved from v2.1.
12. Patch history updated to v2.2.3.

Important:
- This patch does not include placeholder files.
- This patch does not require any DB schema change.
- Restart the app after applying the patch.
