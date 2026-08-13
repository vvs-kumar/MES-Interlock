# MES-Interlock

## MES-Based Process Monitoring & Interlock Alarm System

A **Python/PyQt6-based manufacturing monitoring application** that continuously reads live production data from a **Microsoft SQL Server MES database**, evaluates the current process state against configurable process-flow and time-based rules, and generates **WARNING / CRITICAL alarms** when process limits or staging-time requirements are exceeded.

The system is designed for semiconductor/manufacturing environments where **process sequence, staging time, machine status, unit/lot traceability, and production quality controls** need to be monitored continuously.

---

## Key Capabilities

* **Live MES/SQL Server monitoring**
* **Configurable process flow**
* **Time-based staging monitoring**
* **WARNING / CRITICAL alarm generation**
* **Unit, lot, tray, carrier and machine traceability**
* **Process sequence validation**
* **Live KPI dashboard**
* **Yield and alarm-status monitoring**
* **Raw data inspection**
* **CSV export**
* **Reports and alarm history**
* **Role-based access control**
* **Admin-only configuration management**
* **Multiple encrypted database profiles**
* **Configurable alarm sounds**
* **Dark / Light UI themes**
* **Performance throttling for large datasets**

---

## How It Works

The application follows this basic workflow:

```text
             MES / SQL SERVER
                    │
                    ▼
          Database Polling Worker
                    │
                    ▼
             Raw MES Records
                    │
                    ▼
            Analysis Engine
                    │
        ┌───────────┴───────────┐
        │                       │
        ▼                       ▼
 Process Flow Rules        Time / Staging Rules
        │                       │
        └───────────┬───────────┘
                    ▼
             Status Evaluation
                    │
       ┌────────────┼────────────┐
       ▼            ▼            ▼
       OK         WARNING      CRITICAL
                    │            │
                    └──────┬─────┘
                           ▼
                  Alarm / Popup / Sound
```

The database polling worker periodically retrieves the latest MES records. The `AnalysisEngine` normalizes the records and evaluates them against the configured process flow and timing rules.

---

# Technology Stack

| Component             | Technology                    |
| --------------------- | ----------------------------- |
| Programming Language  | Python                        |
| GUI                   | PyQt6                         |
| Database              | Microsoft SQL Server          |
| Database Connectivity | pyodbc                        |
| Data Processing       | pandas                        |
| Excel Support         | openpyxl                      |
| Configuration         | JSON                          |
| Security              | Encrypted configuration store |
| Export                | CSV                           |
| Architecture          | Modular desktop application   |

Dependencies are defined in `requirements.txt`: PyQt6, pyodbc, pandas and openpyxl.

---

# Project Structure

```text
MES-Interlock/
│
├── config/
│   ├── alarm_settings.json
│   ├── db_config.json
│   ├── db_config.enc
│   ├── db_profiles.enc
│   ├── performance_settings.json
│   ├── process_flow.json
│   ├── stage_settings.json
│   ├── secure_store.key
│   └── users.enc
│
├── core/
│   ├── alarm_sound.py
│   ├── analysis_engine.py
│   ├── config_manager.py
│   ├── db.py
│   ├── db_profile_manager.py
│   ├── export_engine.py
│   ├── logger.py
│   ├── performance_manager.py
│   ├── process_flow.py
│   ├── secure_store.py
│   ├── user_manager.py
│   └── worker_threads.py
│
├── exports/
│
├── logs/
│
├── resources/
│   └── logo/
│
├── tools/
│   └── secure_store_recovery.py
│
├── ui/
│   ├── alarm_dialog.py
│   ├── login.py
│   ├── main_window.py
│   ├── reports.py
│   ├── settings.py
│   ├── theme.py
│   └── widgets.py
│
├── requirements.txt
└── README.md
```

The repository separates the **database/analysis/configuration layer** under `core/` from the **PyQt6 presentation layer** under `ui/`.

---

# Installation

## 1. Clone the Repository

```bash
git clone https://github.com/vvs-kumar/MES-Interlock.git
cd MES-Interlock
```

## 2. Create a Virtual Environment

### Windows

```powershell
python -m venv .venv
.venv\Scripts\activate
```

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

## 3. Install Python Dependencies

```bash
pip install -r requirements.txt
```

The project currently requires:

```text
PyQt6>=6.6.0
pyodbc>=5.1.0
pandas>=2.0.0
openpyxl>=3.1.0
```

---

# SQL Server Requirement

The application connects to **Microsoft SQL Server** through ODBC.

The current database implementation expects the MES table:

```text
dbo.ETL_Laser
```

and uses SQL Server connectivity through `pyodbc`.

The default database configuration is based around:

```text
Driver: ODBC Driver 18 for SQL Server
Database: ADAYAR_ETL
```

The application also supports configurable:

* Server
* Database
* User ID
* Password
* Encryption
* Trust Server Certificate
* Polling interval
* Number of rows
* Lookback period

These values are managed through the application's database configuration/profile system.

> **Important:** Do not commit real production database credentials, passwords, or encryption keys to a public repository.

---

# Database Configuration

After launching the application, an administrator can configure the database from:

```text
Settings → DATABASE
```

The application provides database-profile management, allowing profiles to be:

* Added
* Updated
* Selected
* Deleted
* Tested

The application also supports encrypted database-profile storage.

Use:

```text
TEST CONNECTION
```

to verify that the application can connect to SQL Server.

---

# Process Flow Configuration

The process flow determines how the application understands the manufacturing route.

Current configuration example:

```text
REEL_TO_TRAY_STI
        ↓
EVO_LASER
        ↓
AVI_IQC
        ↓
AVI_IPQC
        ↓
AVI_OQC
        ↓
DETACH3
```

The process flow is configurable and can define:

* Process/stage name
* Enabled/disabled status
* Processing mode
* Warning limit
* Critical limit
* Unit ID columns
* Lot columns
* Tray columns
* Carrier columns
* Machine columns
* Check-in timestamps
* Check-out timestamps

The current `process_flow.json` contains multiple monitoring modes, including:

```text
event_complete
start_end
presence_complete
```

---

# Staging / Inter-Process Monitoring

The application can monitor the time between process stages.

Example:

```text
EVO_LASER
     │
     │ maximum allowed staging time
     ▼
AVI_IQC
```

The staging rules are configured through `stage_settings.json`.

For example:

```json
{
    "from": "EVO_LASER",
    "to": "AVI_IQC",
    "limit_minutes": 45,
    "enabled": true
}
```

The application compares the relevant MES timestamps against these configured limits.

---

# Warning and Critical Logic

Alarm behavior can be configured using:

```text
config/alarm_settings.json
```

Example:

```json
{
    "theme": "light",
    "warning_sound": "Ring08",
    "critical_sound": "ringout",
    "sound_enabled": true,
    "warning_percent": 90
}
```

By default, the warning threshold is configured at **90% of the applicable limit**.

Example:

```text
Process Limit = 60 minutes

0 ─────────────────────────────── 60 min
              │             │
              │             │
          WARNING         CRITICAL
           54 min          60 min
```

The exact warning/critical values are determined by the configured process-flow rules.

---

# User Login & Access Control

The application includes a login system using:

```text
Employee ID
Password
```

Authentication is handled through the user-management component.

The application supports role-based access, including administrative access.

Administrative settings are restricted to users with the appropriate role.

---

# Dashboard

After login, the application provides a live monitoring dashboard.

### Main Dashboard

The dashboard provides:

* Total records
* GOOD status
* NG status
* WARNING status
* Yield %
* Current process information
* Machine information
* Alarm groups
* Summary information

The dashboard also provides search functionality across fields such as:

```text
Unit
Lot
Tray
Machine
Status
```

---

# Dashboard Tabs

## LIVE ALARMS

Displays the current active monitoring records.

Typical information includes:

```text
ID
Unit / Build
Lot / Tray
Current Stage
State
Expected Next
Machine
Last Timestamp
Age
Warning
Limit
Status
```

## WARNING

Displays records currently approaching or exceeding the configured warning threshold.

## CRITICAL

Displays records that have reached a configured critical condition.

Critical alarms can trigger popup notifications and configured alarm sounds.

## RAW LATEST

Displays the latest raw MES data for troubleshooting and engineering analysis.

---

# Alarm Handling

When a warning or critical condition is detected, the system groups related alarms using information such as:

* Status
* Current stage
* Lot/tray
* Expected next process

This helps prevent the same underlying condition from producing unnecessary repeated popups.

The application also supports alarm acknowledgement and sound control.

---

# Data Refresh

The application uses a background polling worker to retrieve MES data without blocking the GUI.

The worker:

1. Loads database configuration.
2. Loads process-flow configuration.
3. Queries the MES database.
4. Retrieves the configured lookback window.
5. Passes the records to the analysis engine.
6. Calculates KPIs and issue summaries.
7. Updates the dashboard.
8. Repeats at the configured polling interval.

The current default polling interval is **10 seconds**, with a configurable lookback period of **24 hours**.

---

# Performance Management

The application includes configurable performance controls for live monitoring.

Current settings include:

```text
UI live tick
Table refresh
Analysis refresh
Alarm check
Maximum display rows
Raw row limit
Raw column limit
Adaptive throttling
```

The system can automatically increase UI refresh intervals when rendering becomes expensive, helping maintain responsiveness with larger datasets.

---

# Export

The dashboard provides an:

```text
EXPORT
```

function for exporting monitored records.

Export functionality is implemented through the project's `ExportEngine`.

Generated files are stored under:

```text
exports/
```

---

# Reports

The application includes a dedicated:

```text
REPORTS
```

interface for reviewing monitoring data and results.

---

# Admin Settings

The administrator can access:

```text
Settings
```

with configuration areas including:

### DATABASE

* Database profiles
* Server
* Database
* Credentials
* Polling configuration
* Connection testing

### PROCESS FLOW

* Add process
* Remove process
* Reorder process
* Enable/disable process
* Configure warning/critical limits
* Map database columns
* Fetch database columns

### USER MANAGEMENT

* Add/update users
* Assign roles
* Delete users

### THEME

```text
Dark
Light
```

### ALARM SOUND

* Enable/disable sound
* Warning sound
* Critical sound
* Test warning sound
* Test critical sound
* Stop sound

### MACHINES

Fetch machine names directly from the MES database.

### SYSTEM

Displays application patch/version history.

---

# Adding a New Process

A new manufacturing process can be configured from:

```text
Settings → PROCESS FLOW → ADD
```

Configure:

```text
Enabled
Process
Mode
Warning
Critical
Check-In Columns
Check-Out Columns
```

Database columns can be retrieved using:

```text
FETCH TABLE COLUMNS
```

The process-flow engine then uses the configured columns to determine the process state and timing.

---

# Example Use Case

Consider a manufacturing flow:

```text
Process A
   ↓
Process B
```

with a maximum staging limit of:

```text
60 minutes
```

The MES records the timestamp at Process A.

The application continuously calculates the elapsed time.

```text
0–53 min
    ↓
NORMAL

54–59 min
    ↓
WARNING

≥60 min
    ↓
CRITICAL
```

The exact warning percentage and limits are configurable.

This allows production teams to identify potential staging-time violations **before the material reaches a critical condition**.

---

# Security

The application includes an encrypted configuration mechanism for sensitive database information.

Database configuration is stored through the project's secure-store mechanism rather than relying on a plaintext password as the authoritative configuration.

Security-related files include:

```text
config/db_config.enc
config/db_profiles.enc
config/users.enc
config/secure_store.key
```

Do not share or commit production credentials or encryption keys.

---

# Troubleshooting

## Database Connection Failed

Check:

1. SQL Server is reachable.
2. SQL Server ODBC Driver is installed.
3. Server name is correct.
4. Database name is correct.
5. User credentials are valid.
6. SQL Server allows the connection.
7. Encryption/certificate settings are appropriate.

Use:

```text
Settings → DATABASE → TEST CONNECTION
```

---

## No Data Appearing

Check:

```text
Database connection
        ↓
dbo.ETL_Laser
        ↓
Lookback period
        ↓
Process-flow column mapping
        ↓
Timestamp columns
```

The application currently queries `dbo.ETL_Laser` and filters records using the configured lookback period.

---

## Incorrect Process Status

Check:

```text
Settings → PROCESS FLOW
```

Verify:

* Process order
* Process mode
* Unit columns
* Lot columns
* Tray columns
* Machine columns
* Check-in timestamps
* Check-out timestamps
* Warning limit
* Critical limit

---

## Alarm Not Triggering

Check:

```text
alarm_settings.json
stage_settings.json
process_flow.json
```

and verify:

* Process is enabled.
* Correct timestamp columns are mapped.
* Warning/critical limits are correct.
* Alarm sound is enabled if audible notification is required.
* The record is inside the configured database lookback window.

---

# Configuration Files

| File                        | Purpose                                 |
| --------------------------- | --------------------------------------- |
| `alarm_settings.json`       | Theme and alarm behavior                |
| `process_flow.json`         | Process stages and timing rules         |
| `stage_settings.json`       | Inter-process staging limits            |
| `performance_settings.json` | UI/database performance parameters      |
| `db_config.json`            | Database configuration pointer/settings |
| `db_config.enc`             | Encrypted database configuration        |
| `db_profiles.enc`           | Encrypted database profiles             |
| `users.enc`                 | User information                        |
| `secure_store.key`          | Secure-store encryption key             |

---

# Design Philosophy

The system is designed around three principles:

### 1. Configuration over Hard-Coding

Process stages, limits, database profiles, alarm behavior and performance parameters are configurable without changing the core analysis logic.

### 2. MES-Driven Monitoring

The application uses existing MES production records as the source of truth rather than requiring a separate production data-entry system.

### 3. Real-Time Engineering Visibility

The dashboard converts raw MES records into actionable manufacturing information:

```text
Raw MES Data
     ↓
Process State
     ↓
Elapsed Time
     ↓
Rule Evaluation
     ↓
WARNING / CRITICAL
     ↓
Engineering / Production Action
```

---

# Intended Use

MES-Interlock is suitable for manufacturing environments requiring:

* Process sequence monitoring
* Staging-time monitoring
* MES data monitoring
* Production-line alarms
* Unit/lot traceability
* Process compliance monitoring
* Manufacturing engineering support
* NPI monitoring
* Quality monitoring
* Production escalation

---

# Repository

**GitHub:**
https://github.com/vvs-kumar/MES-Interlock

The repository is currently organized around the `config`, `core`, `ui`, `tools`, `exports`, and `logs` modules/directories.

---

# License

This project is released under the **GNU General Public License v3.0 (GPL-3.0)** according to the repository's license file.

---

## Project Summary

**MES-Interlock is a real-time MES monitoring and process-rule engine that transforms production database data into actionable WARNING/CRITICAL alerts based on configurable process-flow and staging-time requirements.**

It combines:

**Python + PyQt6 + SQL Server + pyodbc + configurable process rules + traceability + real-time alarms + engineering dashboards**

to provide a lightweight manufacturing monitoring solution for production and process engineering teams.
