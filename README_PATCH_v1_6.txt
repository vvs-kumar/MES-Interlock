ETL Laser Alarm Patch v1.6 - Emp ID/User Name, Edit Password Critical Clear, Yield %, Version Control

Apply over v1.5 by replacing/adding these files.

Changes:
1. Critical alarm clear no longer requires only built-in admin password.
   - Any user with role edit or admin can enter only password and clear critical alarm.
   - The software detects the user name from the password and logs/displays cleared-by details in popup message.

2. User Management has been changed:
   - Username field is now Emp ID.
   - New Name field added for operator/user display name.
   - Role still decides access: view, edit, admin.
   - Built-in admin remains protected: Emp ID vvs, Name VVS, Role admin.

3. Login changed:
   - Login uses Emp ID + password.
   - Main UI displays the user's Name instead of Emp ID where possible.

4. KPI card changed:
   - Yield title now shows YIELD %.

5. Version control updated:
   - Application version updated to v1.6.
   - System tab patch history updated through v1.6.

Files included:
- core/user_manager.py
- ui/login.py
- ui/alarm_dialog.py
- ui/settings.py
- ui/main_window.py
- config/alarm_settings.json

Restart application after applying patch.
