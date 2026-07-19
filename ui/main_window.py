from datetime import datetime
from collections import defaultdict
import os, time
from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt,QTimer
from PyQt6.QtGui import QColor,QBrush,QKeySequence,QShortcut
from .widgets import LogoLabel,KpiCard
from .settings import SettingsWindow
from .reports import ReportsWindow
from .alarm_dialog import AlarmDialog
from .theme import DARK_STYLE,LIGHT_STYLE
from core.worker_threads import DbPollWorker
from core.export_engine import ExportEngine
from core.analysis_engine import AnalysisEngine
from core.config_manager import load_stage_settings,load_json
from core.logger import log_error
from core.alarm_sound import AlarmSoundPlayer
from core.performance_manager import load_performance_settings, clamp_int

ROOT=os.path.dirname(os.path.dirname(__file__))
ALARM_CFG=os.path.join(ROOT,'config','alarm_settings.json')
SIGNATURE='VVS | TATA SEMICONDUCTOR ASSEMBLY AND TEST'
VERSION='2.4'

def load_alarm_cfg():
    return load_json(ALARM_CFG,{'theme':'dark','warning_sound':'Beep','critical_sound':'Beep','sound_enabled':True,'warning_percent':90})

def now_ms():
    return int(time.monotonic()*1000)

class MainWindow(QMainWindow):
    def __init__(self,user='vvs',role='admin'):
        super().__init__()
        self.user=user; self.role=role
        self.records=[]; self.acknowledged=set(); self.open_alarm_keys=set(); self.worker=None; self.sound=AlarmSoundPlayer()
        self.raw_dirty=True; self._table_modes_applied=set(); self._last_table_signature={}
        self.perf=load_performance_settings()
        self.ui_live_tick_ms=clamp_int(self.perf.get('ui_live_tick_ms'),500,10000,2000)
        self.table_refresh_ms=clamp_int(self.perf.get('table_refresh_ms'),500,15000,3000)
        self.analysis_refresh_ms=clamp_int(self.perf.get('analysis_refresh_ms'),500,15000,2000)
        self.alarm_check_ms=clamp_int(self.perf.get('alarm_check_ms'),500,10000,1000)
        self.max_display_rows=clamp_int(self.perf.get('max_display_rows'),100,50000,2000)
        self.raw_row_limit=clamp_int(self.perf.get('raw_row_limit'),50,5000,200)
        self.raw_col_limit=clamp_int(self.perf.get('raw_col_limit'),20,500,160)
        self._last_analysis_ms=0; self._last_table_ms=0; self._last_alarm_ms=0; self._last_kpi_ms=0
        cfg=load_alarm_cfg(); QApplication.instance().setStyleSheet(LIGHT_STYLE if cfg.get('theme')=='light' else DARK_STYLE)
        self.setWindowTitle('ETL Laser Live Alarm System'); self.resize(1500,880)
        self.stack=QStackedWidget(); self.setCentralWidget(self.stack)
        self.signature_label=QLabel(SIGNATURE); self.signature_label.setAlignment(Qt.AlignmentFlag.AlignCenter); self.statusBar().addWidget(self.signature_label,1)
        self.statusBar().showMessage(f'Ready | Emp ID: {user} | Role: {role} | Version {VERSION} | Target CPU ~{self.perf.get("target_cpu_percent",30)}%')
        self.home=self.build_home(); self.dashboard=self.build_dashboard(); self.stack.addWidget(self.home); self.stack.addWidget(self.dashboard)
        QShortcut(QKeySequence.StandardKey.Copy,self).activated.connect(self.copy_selected)
        self.clock=QTimer(self); self.clock.timeout.connect(self.live_tick); self.clock.start(self.ui_live_tick_ms)
        self.alarm_timer=QTimer(self); self.alarm_timer.timeout.connect(self.check_alarms); self.alarm_timer.start(self.alarm_check_ms)
        self.start_polling()

    def can_settings(self): return self.role=='admin'
    def build_home(self):
        w=QWidget(); lay=QVBoxLayout(w); lay.setContentsMargins(40,30,40,24); lay.setSpacing(20)
        lay.addWidget(LogoLabel(130)); title=QLabel('ETL Laser Live Alarm System'); title.setObjectName('Title'); title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub=QLabel('ADAYAR_ETL | SQL Server Live Monitoring | Warning/Critical Alarm System'); sub.setObjectName('SubTitle'); sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.addWidget(title); lay.addWidget(sub); grid=QGridLayout(); grid.setSpacing(18)
        for i,(text,fn) in enumerate([('VIEW LIVE DASHBOARD',self.show_dashboard),('REFRESH',self.manual_refresh),('EXPORT',self.export_csv),('REPORTS',self.show_reports),('SETTINGS',self.show_settings),('EXIT',self.close)]):
            b=QPushButton(text); b.setMinimumHeight(58); b.clicked.connect(fn)
            if text=='SETTINGS' and not self.can_settings(): b.setDisabled(True)
            grid.addWidget(b,i//2,i%2)
        lay.addLayout(grid); lay.addStretch(); return w
    def header(self):
        box=QFrame(); l=QHBoxLayout(box); l.setContentsMargins(12,10,12,10); l.addWidget(LogoLabel(70),1)
        self.meta=QLabel('Project: ETL Laser Alarm\nDatabase: ADAYAR_ETL\nTable: dbo.ETL_Laser\nEmp ID: '+self.user+'\nLast Refresh: -')
        self.meta.setObjectName('SubTitle'); l.addWidget(self.meta,3); self.kpi_cards={}
        for name,color in [('GOOD','#00C853'),('NG','#D50000'),('WARNING','#FFA726'),('YIELD %','#42a5f5'),('TOTAL','#64b5f6')]:
            c=KpiCard(name,color); self.kpi_cards[name]=c; l.addWidget(c,1)
        return box
    def build_dashboard(self):
        w=QWidget(); lay=QVBoxLayout(w); lay.setContentsMargins(14,14,14,8); lay.setSpacing(10); lay.addWidget(self.header())
        tb=QHBoxLayout()
        for text,fn in [('BACK',lambda:self.stack.setCurrentWidget(self.home)),('REFRESH',self.manual_refresh),('EXPORT',self.export_csv),('COPY SELECTED',self.copy_selected),('SETTINGS',self.show_settings)]:
            b=QPushButton(text); b.clicked.connect(fn)
            if text=='SETTINGS' and not self.can_settings(): b.setDisabled(True)
            tb.addWidget(b)
        self.search=QLineEdit(); self.search.setPlaceholderText('Search unit, lot, tray, machine, status...'); self.search.textChanged.connect(lambda:self.populate_current_tab(force=True))
        tb.addWidget(self.search,1); lay.addLayout(tb)
        self.tabs=QTabWidget(); self.table=QTableWidget(); self.warn_table=QTableWidget(); self.crit_table=QTableWidget(); self.raw_table=QTableWidget()
        self.tabs.addTab(self.table,'LIVE ALARMS'); self.tabs.addTab(self.warn_table,'WARNING'); self.tabs.addTab(self.crit_table,'CRITICAL'); self.tabs.addTab(self.raw_table,'RAW LATEST')
        self.tabs.currentChanged.connect(self.on_tab_changed); lay.addWidget(self.tabs,5)
        panel=QFrame(); al=QHBoxLayout(panel); self.issue_card=KpiCard('TOP CRITICAL STATION','#FFA726'); self.hotspot_card=KpiCard('MACHINE ID','#D50000'); self.repeat_card=KpiCard('ALARM GROUPS','#42a5f5'); self.summary_card=KpiCard('SUMMARY','#00C853')
        for c in [self.issue_card,self.hotspot_card,self.repeat_card,self.summary_card]: al.addWidget(c)
        lay.addWidget(panel,1); return w
    def start_polling(self):
        self.worker=DbPollWorker(); self.worker.data_ready.connect(self.on_data); self.worker.error.connect(self.on_error); self.worker.start()
    def manual_refresh(self):
        self.raw_dirty=True; self._last_analysis_ms=0; self._last_table_ms=0; self._last_alarm_ms=0; self._last_table_signature.clear(); self.statusBar().showMessage('Refresh requested. Waiting for next polling cycle...')
    def live_tick(self):
        try:
            t=now_ms(); raws=[r.get('Raw',{}) for r in self.records]
            # Recalculate live ages/status at a controlled interval instead of every second.
            if raws and t-self._last_analysis_ms>=self.analysis_refresh_ms:
                self.records=AnalysisEngine(load_stage_settings()).normalize(raws)
                self._last_analysis_ms=t
                self.refresh_kpis_from_current_records()
            # Repaint table less often than the internal alarm check.
            if t-self._last_table_ms>=self.table_refresh_ms:
                self.populate_current_tab()
                self._last_table_ms=t
        except Exception as e: log_error(str(e))
    def refresh_kpis_from_current_records(self):
        eng=AnalysisEngine(load_stage_settings()); kpis=eng.kpis(self.records); s,m,t,h=eng.issue_summary(self.records)
        for k,v in kpis.items():
            target='YIELD %' if k=='YIELD' else k
            if target in self.kpi_cards: self.kpi_cards[target].set_value(v)
        self.issue_card.set_value(t); self.hotspot_card.set_value(h); self.repeat_card.set_value(len(s)); self.summary_card.set_value(f"{kpis.get('TOTAL',0)} rows")
    def on_data(self,records,kpis,summary):
        self.records=records; self.raw_dirty=True; self._last_table_signature.clear()
        self.refresh_kpis_from_current_records(); self.meta.setText(f"Project: ETL Laser Alarm\nDatabase: ADAYAR_ETL\nTable: dbo.ETL_Laser\nEmp ID: {self.user}\nLast Refresh: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        self.populate_current_tab(force=True); self.check_alarms(); self.statusBar().showMessage('Completed | Last 24 hours data loaded | Performance mode active')
    def on_error(self,msg): self.statusBar().showMessage('Database error: '+msg[:160])
    def on_tab_changed(self,index): self.populate_current_tab(force=True)
    def current_table_and_status(self):
        idx=self.tabs.currentIndex(); return (self.table,None) if idx==0 else (self.warn_table,'WARNING') if idx==1 else (self.crit_table,'CRITICAL') if idx==2 else (self.raw_table,'RAW')
    def rows_for(self,status=None):
        q=self.search.text().lower() if hasattr(self,'search') else ''
        rows=[r for r in self.records if (status is None or r.get('Status')==status)]
        return [r for r in rows if not q or q in str(r).lower()]
    def table_signature(self,status,data):
        if not data: return (status,0,'')
        # Include status/current stage/ID samples but not Age, so age ticking does not force repaint every cycle.
        sample=data[:15]
        token='|'.join(str(r.get('ID',''))+str(r.get('Status',''))+str(r.get('Current Stage',''))+str(r.get('Expected Next','')) for r in sample)
        return (status,len(data),token,self.search.text())
    def populate_current_tab(self,force=False):
        table,status=self.current_table_and_status()
        if status=='RAW':
            if self.raw_dirty or force:
                self.populate_raw(); self.raw_dirty=False
            return
        data=self.rows_for(status)
        sig=self.table_signature(status,data)
        if not force and self._last_table_signature.get(id(table))==sig:
            return
        self._last_table_signature[id(table)]=sig
        self.populate_table(table,data)
    def apply_table_mode(self,table,raw=False):
        key=id(table)
        if key in self._table_modes_applied: return
        table.setAlternatingRowColors(True); table.verticalHeader().setDefaultSectionSize(24)
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive if raw else QHeaderView.ResizeMode.Stretch)
        table.horizontalHeader().setDefaultSectionSize(140); self._table_modes_applied.add(key)
    def visible_slice(self,data):
        if len(data)>self.max_display_rows:
            self.statusBar().showMessage(f'Displaying first {self.max_display_rows} of {len(data)} rows for performance. Export still uses full data.')
        return data[:self.max_display_rows]
    def populate_table(self,table,data):
        start=now_ms()
        try:
            self.apply_table_mode(table,False); data=self.visible_slice(data)
            cols=['ID','Unit/Build','Lot/Tray','Current Stage','State','Expected Next','Machine','Last Timestamp','Age','Warning','Limit','Status']
            table.setUpdatesEnabled(False); table.setSortingEnabled(False); table.clearContents(); table.setRowCount(len(data)); table.setColumnCount(len(cols)); table.setHorizontalHeaderLabels(cols)
            for i,r in enumerate(data):
                vals={'State':r.get('Current Station State','')}
                for j,c in enumerate(cols):
                    item=QTableWidgetItem(str(vals.get(c,r.get(c,'')))); item.setToolTip('\n'.join([f'{k}: {v}' for k,v in r.items() if k!='Raw']))
                    if r.get('Status')=='CRITICAL': item.setBackground(QColor('#8b0000')); item.setForeground(QBrush(QColor('#ffffff')))
                    elif r.get('Status')=='WARNING': item.setBackground(QColor('#7a4b00')); item.setForeground(QBrush(QColor('#ffffff')))
                    elif r.get('Status') in ['OK','COMPLETED']: item.setBackground(QColor('#005522')); item.setForeground(QBrush(QColor('#ffffff')))
                    table.setItem(i,j,item)
            table.setSortingEnabled(True); table.setUpdatesEnabled(True)
        except Exception as e:
            table.setUpdatesEnabled(True); log_error(str(e))
        finally:
            elapsed=now_ms()-start
            if self.perf.get('enable_adaptive_throttle',True) and elapsed>int(self.perf.get('heavy_render_ms_threshold',700)):
                max_ms=int(self.perf.get('max_ui_live_tick_ms',5000)); new_ms=min(max_ms,self.ui_live_tick_ms+500)
                if new_ms!=self.ui_live_tick_ms:
                    self.ui_live_tick_ms=new_ms; self.clock.setInterval(self.ui_live_tick_ms); self.statusBar().showMessage(f'Performance throttle increased UI interval to {self.ui_live_tick_ms} ms')
    def populate_raw(self):
        try:
            self.apply_table_mode(self.raw_table,True); raws=[r.get('Raw',{}) for r in self.records[:self.raw_row_limit]]; keys=sorted({k for row in raws for k in row.keys()}) if raws else []; keys=keys[:self.raw_col_limit]
            self.raw_table.setUpdatesEnabled(False); self.raw_table.setSortingEnabled(False); self.raw_table.clearContents(); self.raw_table.setRowCount(len(raws)); self.raw_table.setColumnCount(len(keys)); self.raw_table.setHorizontalHeaderLabels(keys)
            for i,row in enumerate(raws):
                for j,k in enumerate(keys): self.raw_table.setItem(i,j,QTableWidgetItem(str(row.get(k,''))))
            self.raw_table.setSortingEnabled(True); self.raw_table.setUpdatesEnabled(True); self.statusBar().showMessage(f'Raw Latest loaded: {len(raws)} rows, {len(keys)} columns')
        except Exception as e: self.raw_table.setUpdatesEnabled(True); log_error(str(e))
    def copy_selected(self):
        try:
            table,status=self.current_table_and_status(); ranges=table.selectedRanges()
            if not ranges: self.statusBar().showMessage('No table selection to copy'); return
            rows=sorted({r for rg in ranges for r in range(rg.topRow(),rg.bottomRow()+1)}); cols=range(table.columnCount())
            lines=[]; headers=[table.horizontalHeaderItem(c).text() if table.horizontalHeaderItem(c) else '' for c in cols]; lines.append('\t'.join(headers))
            for r in rows: lines.append('\t'.join(table.item(r,c).text() if table.item(r,c) else '' for c in cols))
            QApplication.clipboard().setText('\n'.join(lines)); self.statusBar().showMessage(f'Copied {len(rows)} row(s) to clipboard')
        except Exception as e: log_error(str(e)); QMessageBox.warning(self,'Copy Failed',str(e))
    def alarm_groups(self):
        groups=defaultdict(list)
        for r in self.records:
            if r.get('Status') in ('WARNING','CRITICAL'):
                common=r.get('Lot/Tray') if r.get('Lot/Tray') not in ('','-') else 'NO_COMMON_LOT_OR_TRAY'; groups[(r.get('Status'),r.get('Current Stage'),common,r.get('Expected Next',''))].append(r)
        return groups
    def popup_key_for(self,key,rows):
        cfg=load_alarm_cfg(); status,stage,common,nextv=key; lim=max([float(r.get('Limit Min',0) or 0) for r in rows]) if rows else 0
        return f'{status}|{stage}|{common}|{nextv}|count={len(rows)}|limit={lim}|warn={cfg.get("warning_percent",90)}'
    def cleanup_acknowledged(self,current): self.acknowledged={k for k in self.acknowledged if k in current}
    def check_alarms(self):
        try:
            cfg=load_alarm_cfg(); groups=self.alarm_groups(); current={self.popup_key_for(k,v) for k,v in groups.items()}; self.cleanup_acknowledged(current)
            for key,rows in groups.items():
                popup_key=self.popup_key_for(key,rows)
                if popup_key in self.acknowledged or popup_key in self.open_alarm_keys: continue
                self.open_alarm_keys.add(popup_key); dlg=AlarmDialog(rows,self.sound if cfg.get('sound_enabled',True) else None,cfg.get('warning_sound','Beep'),cfg.get('critical_sound','Beep'),self,current_emp_id=self.user,current_role=self.role); dlg.move(self.geometry().center()-dlg.rect().center()); res=dlg.exec(); self.open_alarm_keys.discard(popup_key); self.sound.stop()
                if res==QDialog.DialogCode.Accepted: self.acknowledged.add(popup_key)
                break
        except Exception as e: log_error(str(e))
    def export_csv(self): ok,path=ExportEngine().export_csv(self.records); QMessageBox.information(self,'Export',f'Export Completed:\n{path}' if ok else f'Export Failed:\n{path}')
    def show_dashboard(self): self.stack.setCurrentWidget(self.dashboard)
    def show_settings(self):
        if not self.can_settings(): QMessageBox.warning(self,'Access Denied','Settings access is allowed only for admin users.'); return
        SettingsWindow(self).exec()
    def show_reports(self): ReportsWindow(self.records,self).exec()
    def closeEvent(self,event):
        try:
            self.sound.stop()
            if self.worker: self.worker.stop()
        except Exception as e: log_error(str(e))
        event.accept()
