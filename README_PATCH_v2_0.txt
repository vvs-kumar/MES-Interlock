ETL Laser Alarm Patch v2.0 - Flexible Process Flow Settings

Apply over v1.9 by replacing/adding these files:
- core/process_flow.py
- core/analysis_engine.py
- core/db.py
- ui/settings.py
- config/process_flow.json

Main change:
The old fixed Stage Time transition table is replaced by a flexible Process Flow list.

What is new:
1. Settings > PROCESS FLOW tab
   - Ordered process list.
   - Move Up and Move Down buttons.
   - Enable/Disable each process.
   - Change process name.
   - Change Warning time in Hours + Minutes.
   - Change Critical time in Hours + Minutes.
   - Mode supports:
     event_complete: one timestamp means completed and waiting for next process.
     start_end: start means WIP, end means completed and waiting for next process.
     presence_complete: presence means final/complete stage.

2. Table column discovery
   - Settings can fetch dbo.ETL_Laser column names from SQL Server.
   - Columns are shown in Available DB Columns list.
   - This helps validate mappings and future changes.

3. Flexible processor
   - Dashboard current/next stage now follows config/process_flow.json order.
   - Warning and critical limits come from the selected process row.
   - The flow can be changed without editing Python code.

4. Patch history appended
   - System tab includes v2.0 changes.

Important:
The process flow can be changed safely from Settings. After changing process order/time, click SAVE SETTINGS. The next polling/timer refresh uses the updated flow.
