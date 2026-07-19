ETL Laser Alarm Patch v2.1 - Copy Selected Rows, Skip Detection, Compact Process Flow UI

Apply over v2.0 by replacing/adding:
- core/process_flow.py
- core/analysis_engine.py
- ui/settings.py
- ui/main_window.py
- config/process_flow.json

Changes:
1. Copy from table view
   - Added COPY SELECTED button.
   - Ctrl+C copies selected rows from Live/Warning/Critical/Raw tabs.
   - For processed tables it copies: ID, Unit/Build, Lot/Tray, Current Stage, State, Expected Next, Last Timestamp, Age, Warning, Limit, Status.
   - This makes it easy to copy Unit ID, ID, time and Lot ID, such as CL9Y6421884.

2. DETACH3 false completion fixed
   - DETACH3 no longer uses insertion_timestamp as proof of process completion.
   - DETACH3 is recognized only when DETACH3 carrier/tray fields are populated.
   - Unit CL9Y6421884 with only REEL_TO_TRAY_STI data should now show REEL_TO_TRAY_STI with next EVO_LASER, not DETACH3 completed.

3. Process skipped detection
   - If a later process has data while an earlier enabled process is missing, the unit becomes CRITICAL.
   - Current station shows the reached later process.
   - Expected Next shows SKIPPED: process_name.
   - Alarms are grouped by lot/tray and missing process.
   - Acknowledgement clears the popup like other alarm groups.

4. Settings UI compacted
   - Available DB Columns moved to the bottom of Process Flow tab.
   - Process table now uses full width and is easier to read.

5. Patch history appended through v2.1.
