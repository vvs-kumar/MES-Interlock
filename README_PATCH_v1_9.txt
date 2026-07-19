ETL Laser Alarm Patch v1.9 - Last 24 Hours Fetch + Session Critical Clear

Apply over v1.8 / v1.7 by replacing these files:
- core/db.py
- ui/alarm_dialog.py
- ui/main_window.py

Changes:
1. DB fetch now returns only last 24 hours based on insertion_timestamp.
2. If a logged-in user has edit/admin role, critical popup can be cleared by pressing CLEAR AS CURRENT USER.
3. View users still need an edit/admin Emp ID + password to clear critical alarms.
4. Version updated to 1.9.

Optional config key:
"lookback_hours": 24
