ETL Laser Alarm Patch v1.7 - Privacy Corrected Critical Clear

Apply over v1.6 by replacing/adding these files.

Privacy correction:
1. Critical alarm clear no longer identifies a user from password alone.
2. Critical alarm clear now requires Emp ID + Password.
3. Only users with role edit or admin can clear a critical alarm.
4. Popup confirmation displays only Emp ID and role, not the user's name.
5. The full user details remain available only in Admin Settings > User Management.
6. Normal dashboard/operator display uses Emp ID only.
7. Version history updated to v1.7.

Files included:
- core/user_manager.py
- ui/alarm_dialog.py
- ui/settings.py
- ui/main_window.py
- main.py

Restart application after applying patch.
