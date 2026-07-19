DARK_STYLE = """
* { font-family: Segoe UI, Arial; font-size: 10pt; color: #f3f4f6; }
QWidget, QDialog { background: #1f1f1f; color: #f3f4f6; }
QFrame, QGroupBox { background: #171717; border: 1px solid #313131; border-radius: 10px; color: #f3f4f6; }
QLabel { color: #f3f4f6; background: transparent; }
QLabel#Title { font-size: 26pt; font-weight: 800; color: #f3f4f6; }
QLabel#SubTitle { font-size: 12pt; color: #9fb3c8; }
QLabel#KpiValue { font-size: 24pt; font-weight: 800; }
QLabel#KpiName { font-size: 10pt; color: #9fb3c8; font-weight: 700; }
QPushButton { min-height: 34px; border-radius: 8px; border: 1px solid #64b5f6; background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 #1976d2, stop:1 #42a5f5); color: white; font-weight: 700; padding: 6px 14px; }
QPushButton:disabled { background: #555; border: 1px solid #666; color: #aaa; }
QLineEdit, QSpinBox, QComboBox, QTextEdit, QListWidget { background: #171717; border: 1px solid #313131; border-radius: 8px; min-height: 30px; padding: 4px 8px; color: #f3f4f6; selection-background-color:#1976d2; selection-color:white; }
QComboBox QAbstractItemView { background:#171717; color:#f3f4f6; selection-background-color:#1976d2; selection-color:white; }
QCheckBox { color:#f3f4f6; background:transparent; }
QTableWidget { background: #171717; alternate-background-color: #202020; gridline-color: #313131; border: 1px solid #313131; border-radius: 10px; selection-background-color: #1976d2; selection-color:white; color:#f3f4f6; }
QHeaderView::section { background: #111; color: #f3f4f6; border: 1px solid #313131; padding: 6px; font-weight: 700; }
QTabWidget::pane { border: 1px solid #313131; }
QTabBar::tab { background:#171717; color:#f3f4f6; padding: 8px 14px; border: 1px solid #313131; }
QTabBar::tab:selected { background: #1976d2; color: white; }
QTabBar::tab:!selected { color:#dbeafe; }
QStatusBar { background:#171717; color:#dbeafe; }
"""
LIGHT_STYLE = """
* { font-family: Segoe UI, Arial; font-size: 10pt; color: #111827; }
QWidget, QDialog { background: #f3f4f6; color: #111827; }
QFrame, QGroupBox { background: #ffffff; border: 1px solid #cbd5e1; border-radius: 10px; color:#111827; }
QLabel { color:#111827; background: transparent; }
QLabel#Title { font-size: 26pt; font-weight: 800; color: #111827; }
QLabel#SubTitle { font-size: 12pt; color: #1f2937; }
QLabel#KpiValue { font-size: 24pt; font-weight: 800; }
QLabel#KpiName { font-size: 10pt; color: #1f2937; font-weight: 700; }
QPushButton { min-height: 34px; border-radius: 8px; border: 1px solid #1976d2; background: #42a5f5; color: white; font-weight: 700; padding: 6px 14px; }
QPushButton:disabled { background: #d1d5db; border: 1px solid #9ca3af; color: #6b7280; }
QLineEdit, QSpinBox, QComboBox, QTextEdit, QListWidget { background: #ffffff; border: 1px solid #cbd5e1; border-radius: 8px; min-height: 30px; padding: 4px 8px; color: #111827; selection-background-color:#90caf9; selection-color:#111827; }
QComboBox QAbstractItemView { background:#ffffff; color:#111827; selection-background-color:#90caf9; selection-color:#111827; }
QCheckBox { color:#111827; background:transparent; }
QTableWidget { background: #ffffff; alternate-background-color: #f9fafb; gridline-color: #cbd5e1; border: 1px solid #cbd5e1; border-radius: 10px; selection-background-color: #90caf9; selection-color:#111827; color:#111827; }
QHeaderView::section { background: #e5e7eb; color: #111827; border: 1px solid #cbd5e1; padding: 6px; font-weight: 700; }
QTabWidget::pane { border: 1px solid #cbd5e1; background:#f3f4f6; }
QTabBar::tab { background:#e5e7eb; color:#111827; padding: 8px 14px; border: 1px solid #cbd5e1; }
QTabBar::tab:selected { background: #1976d2; color: white; }
QTabBar::tab:!selected { color:#111827; }
QStatusBar { background:#f8fafc; color:#111827; border-top:1px solid #cbd5e1; }
"""
STYLE = DARK_STYLE
