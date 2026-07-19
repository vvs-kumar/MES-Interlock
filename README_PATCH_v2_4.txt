ETL Laser Alarm Patch v2.4 - Performance Optimization

Apply over the current working v2.3 fixed secure-store baseline.

Files included:
- core/performance_manager.py   NEW
- ui/main_window.py             REPLACE
- config/performance_settings.json NEW

What it improves:
1. Reduces UI lag by throttling full table repaint.
2. Keeps DB polling and analysis separated from UI rendering.
3. Reduces CPU spikes by controlling live recalculation and table refresh frequency.
4. Adds adaptive throttle. If table rendering is slow, UI timer automatically relaxes.
5. Prevents Raw Latest heavy load from refreshing every tick.
6. Caps visible display rows to avoid overloading RAM/CPU while full records remain available for export.
7. Keeps alarms active and checks them separately from table rendering.

Important:
- Windows/Python cannot guarantee an exact fixed 30 percent CPU limit from inside PyQt.
- This patch targets around 30 percent by throttling expensive work and avoiding unnecessary redraws.
- If you want faster UI, lower ui_live_tick_ms/table_refresh_ms.
- If you want lower CPU, increase ui_live_tick_ms/table_refresh_ms.

Version history addition:
Version 2.4 - Performance Optimization
- Added performance_settings.json.
- Added adaptive UI refresh throttling.
- Added reduced table repaint logic.
- Added safer raw tab refresh behavior.
- Added display row cap to reduce memory load.
