from datetime import datetime
from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt,QTimer
from PyQt6.QtGui import QColor
from .widgets import LogoLabel,KpiCard
from .settings import SettingsWindow
from .reports import ReportsWindow
from .alarm_dialog import AlarmDialog
from core.worker_threads import DbPollWorker
from core.export_engine import ExportEngine
from core.analysis_engine import AnalysisEngine
from core.config_manager import load_stage_settings
from core.logger import log_error
class MainWindow(QMainWindow):
    def __init__(self,user='vvs'):
        super().__init__(); self.user=user; self.records=[]; self.acknowledged=set(); self.open_alarm_keys=set(); self.worker=None; self.setWindowTitle('ETL Laser Live Alarm System'); self.resize(1500,880); self.stack=QStackedWidget(); self.setCentralWidget(self.stack); self.statusBar().showMessage(f'Ready | User: {user} | Version 1.1'); self.home=self.build_home(); self.dashboard=self.build_dashboard(); self.stack.addWidget(self.home); self.stack.addWidget(self.dashboard); self.clock=QTimer(self); self.clock.timeout.connect(self.live_tick); self.clock.start(1000); self.start_polling()
    def build_home(self):
        w=QWidget(); lay=QVBoxLayout(w); lay.setContentsMargins(40,30,40,24); lay.setSpacing(20); lay.addWidget(LogoLabel(130)); title=QLabel('ETL Laser Live Alarm System'); title.setObjectName('Title'); title.setAlignment(Qt.AlignmentFlag.AlignCenter); sub=QLabel('ADAYAR_ETL | SQL Server Live Monitoring | Warning at 90% | Critical after max time'); sub.setObjectName('SubTitle'); sub.setAlignment(Qt.AlignmentFlag.AlignCenter); lay.addWidget(title); lay.addWidget(sub); grid=QGridLayout(); grid.setSpacing(18)
        for i,(text,fn) in enumerate([('VIEW LIVE DASHBOARD',self.show_dashboard),('REFRESH',self.manual_refresh),('EXPORT',self.export_csv),('REPORTS',self.show_reports),('SETTINGS',self.show_settings),('EXIT',self.close)]):
            b=QPushButton(text); b.setMinimumHeight(58); b.clicked.connect(fn); grid.addWidget(b,i//2,i%2)
        lay.addLayout(grid); lay.addStretch(); foot=QLabel('TSAT | Manufacturing Engineering | Version 1.1'); foot.setObjectName('SubTitle'); foot.setAlignment(Qt.AlignmentFlag.AlignCenter); lay.addWidget(foot); return w
    def header(self):
        box=QFrame(); l=QHBoxLayout(box); l.setContentsMargins(12,10,12,10); l.addWidget(LogoLabel(70),1); self.meta=QLabel('Project: ETL Laser Alarm\nDatabase: ADAYAR_ETL\nTable: dbo.ETL_Laser\nOperator: Admin\nLast Refresh: -'); self.meta.setObjectName('SubTitle'); l.addWidget(self.meta,3); self.kpi_cards={}
        for name,color in [('GOOD','#00C853'),('NG','#D50000'),('WARNING','#FFA726'),('YIELD','#42a5f5'),('TOTAL','#64b5f6')]: card=KpiCard(name,color); self.kpi_cards[name]=card; l.addWidget(card,1)
        return box
    def build_dashboard(self):
        w=QWidget(); lay=QVBoxLayout(w); lay.setContentsMargins(14,14,14,14); lay.setSpacing(10); lay.addWidget(self.header()); tb=QHBoxLayout()
        for text,fn in [('BACK',lambda:self.stack.setCurrentWidget(self.home)),('REFRESH',self.manual_refresh),('EXPORT',self.export_csv),('SETTINGS',self.show_settings)]: b=QPushButton(text); b.clicked.connect(fn); tb.addWidget(b)
        self.search=QLineEdit(); self.search.setPlaceholderText('Search unit, lot, tray, machine, status...'); self.search.textChanged.connect(self.populate_table); tb.addWidget(self.search,1); lay.addLayout(tb); tabs=QTabWidget(); self.table=QTableWidget(); self.table.setAlternatingRowColors(True); self.table.setSortingEnabled(True); tabs.addTab(self.table,'LIVE ALARMS'); self.raw_table=QTableWidget(); tabs.addTab(self.raw_table,'RAW LATEST'); lay.addWidget(tabs,5); panel=QFrame(); al=QHBoxLayout(panel); self.issue_card=KpiCard('TOP ISSUE','#FFA726'); self.hotspot_card=KpiCard('HOTSPOT','#D50000'); self.repeat_card=KpiCard('ALARM GROUPS','#42a5f5'); self.summary_card=KpiCard('SUMMARY','#00C853'); [al.addWidget(c) for c in [self.issue_card,self.hotspot_card,self.repeat_card,self.summary_card]]; lay.addWidget(panel,1); return w
    def start_polling(self):
        self.worker=DbPollWorker(); self.worker.data_ready.connect(self.on_data); self.worker.error.connect(self.on_error); self.worker.start()
    def manual_refresh(self): self.statusBar().showMessage('Refresh requested. Waiting for next polling cycle...')
    def live_tick(self):
        try:
            # Recalculate elapsed time between DB polls so display advances in seconds, not milliseconds.
            raws=[r.get('Raw',{}) for r in self.records]
            if raws: self.records=AnalysisEngine(load_stage_settings()).normalize(raws); self.populate_table()
        except Exception as e: log_error(str(e))
    def on_data(self,records,kpis,summary):
        try:
            self.records=records
            for k,v in kpis.items():
                if k in self.kpi_cards: self.kpi_cards[k].set_value(v)
            self.issue_card.set_value(summary.get('top_issue','-')); self.hotspot_card.set_value(summary.get('hotspot','-')); self.repeat_card.set_value(len(summary.get('stage',{}))); self.summary_card.set_value(f"{kpis.get('TOTAL',0)} rows"); self.meta.setText(f"Project: ETL Laser Alarm\nDatabase: ADAYAR_ETL\nTable: dbo.ETL_Laser\nOperator: Admin\nLast Refresh: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"); self.populate_table(); self.populate_raw(); self.check_alarms(); self.statusBar().showMessage('Completed | Live data updated')
        except Exception as e: log_error(str(e))
    def on_error(self,msg): self.statusBar().showMessage('Database error: '+msg[:160])
    def populate_table(self):
        try:
            cols=['ID','Unit/Build','Lot/Tray','Current Stage','Expected Next','Machine','Last Timestamp','Age','Limit','Status']; q=self.search.text().lower() if hasattr(self,'search') else ''; data=[r for r in self.records if not q or q in str(r).lower()]; self.table.setSortingEnabled(False); self.table.setRowCount(len(data)); self.table.setColumnCount(len(cols)); self.table.setHorizontalHeaderLabels(cols)
            for i,r in enumerate(data):
                for j,c in enumerate(cols):
                    item=QTableWidgetItem(str(r.get(c,''))); item.setToolTip('\n'.join([f'{k}: {v}' for k,v in r.items() if k!='Raw']))
                    if r.get('Status')=='CRITICAL': item.setBackground(QColor('#7a0000'))
                    elif r.get('Status')=='WARNING': item.setBackground(QColor('#6b4200'))
                    elif r.get('Status') in ['OK','COMPLETED']: item.setBackground(QColor('#003b1f'))
                    self.table.setItem(i,j,item)
            self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); self.table.setSortingEnabled(True)
        except Exception as e: log_error(str(e))
    def populate_raw(self):
        raws=[r.get('Raw',{}) for r in self.records[:200]]; keys=sorted({k for row in raws for k in row.keys()}) if raws else []; self.raw_table.setRowCount(len(raws)); self.raw_table.setColumnCount(len(keys)); self.raw_table.setHorizontalHeaderLabels(keys)
        for i,row in enumerate(raws):
            for j,k in enumerate(keys): self.raw_table.setItem(i,j,QTableWidgetItem(str(row.get(k,''))))
        self.raw_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
    def check_alarms(self):
        for r in self.records:
            if r.get('Status') in ('WARNING','CRITICAL'):
                key=r.get('Alarm Key')
                if key in self.acknowledged or key in self.open_alarm_keys: continue
                self.open_alarm_keys.add(key); dlg=AlarmDialog(r,self); dlg.move(self.geometry().center()-dlg.rect().center()); res=dlg.exec()
                self.open_alarm_keys.discard(key)
                if res==QDialog.DialogCode.Accepted: self.acknowledged.add(key)
                break
    def export_csv(self):
        ok,path=ExportEngine().export_csv(self.records); QMessageBox.information(self,'Export',f'Export Completed:\n{path}' if ok else f'Export Failed:\n{path}')
    def show_dashboard(self): self.stack.setCurrentWidget(self.dashboard)
    def show_settings(self): SettingsWindow(self).exec()
    def show_reports(self): ReportsWindow(self.records,self).exec()
    def closeEvent(self,event):
        try:
            if self.worker: self.worker.stop()
        except Exception as e: log_error(str(e))
        event.accept()
