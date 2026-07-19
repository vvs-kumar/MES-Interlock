import os
from PyQt6.QtWidgets import *
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QApplication
from core.config_manager import load_db_config, save_json, DB_CONFIG, load_json
from core.db import DatabaseClient
from core.logger import log_error
from core.user_manager import UserManager, ROLES, ADMIN_EMP_ID, ADMIN_NAME
from core.alarm_sound import list_windows_sounds, AlarmSoundPlayer
from core.process_flow import load_process_flow, save_process_flow
from ui.theme import DARK_STYLE,LIGHT_STYLE
ROOT=os.path.dirname(os.path.dirname(__file__)); ALARM_CONFIG=os.path.join(ROOT,'config','alarm_settings.json'); DEFAULT_ALARM_CONFIG={'theme':'dark','warning_sound':'Beep','critical_sound':'Beep','sound_enabled':True,'warning_percent':90}
PATCH_HISTORY="""
Version 1.0 - Initial application build
Version 1.1 - Timezone and alarm status correction
Version 1.2 - One-second alarm trigger fix
Version 1.3 - Group alarms and process logic updates
Version 1.4 - Full admin settings UI
Version 1.5 - UI visibility, sound test and repeat popup fix
Version 1.6 - Emp ID/User Name, edit/admin clear support and Yield % label
Version 1.7 - Privacy corrected critical clear using Emp ID + password
Version 1.8 - Raw Latest tab freeze fix
Version 1.9 - Last 24 hours DB fetch and session-based critical clear
Version 2.0 - Flexible Process Flow Settings
Version 2.1 - Copy selected rows, compact process flow UI, DETACH3 false completion fix, and skipped-process critical popup
"""
def load_alarm_settings(): return load_json(ALARM_CONFIG,DEFAULT_ALARM_CONFIG)
class SettingsWindow(QDialog):
    def __init__(self,parent=None):
        super().__init__(parent); self.setWindowTitle('Admin Settings'); self.resize(1180,760); self.db=load_db_config(); self.alarm_cfg=load_alarm_settings(); self.user_manager=UserManager(); self.sound_player=AlarmSoundPlayer(); self.process_flow=load_process_flow(); root=QVBoxLayout(self); self.tabs=QTabWidget(); root.addWidget(self.tabs); self.tabs.addTab(self.db_tab(),'DATABASE'); self.tabs.addTab(self.process_flow_tab(),'PROCESS FLOW'); self.tabs.addTab(self.user_tab(),'USER MANAGEMENT'); self.tabs.addTab(self.theme_tab(),'THEME'); self.tabs.addTab(self.alarm_sound_tab(),'ALARM SOUND'); self.tabs.addTab(self.machine_tab(),'MACHINES'); self.tabs.addTab(self.system_tab(),'SYSTEM'); row=QHBoxLayout(); save=QPushButton('SAVE SETTINGS'); save.clicked.connect(self.save_all); close=QPushButton('CLOSE'); close.clicked.connect(self.accept); row.addStretch(); row.addWidget(save); row.addWidget(close); root.addLayout(row)
    def db_tab(self):
        w=QWidget(); form=QFormLayout(w); self.db_fields={}
        for k in ['driver','server','database','uid','pwd','encrypt','trust_cert','poll_seconds','top_rows','lookback_hours']:
            e=QLineEdit(str(self.db.get(k,'24' if k=='lookback_hours' else '')))
            if k=='pwd': e.setEchoMode(QLineEdit.EchoMode.Password)
            self.db_fields[k]=e; form.addRow(k,e)
        b=QPushButton('TEST CONNECTION'); b.clicked.connect(self.test_db); form.addRow(b); return w
    def process_flow_tab(self):
        w=QWidget(); layout=QVBoxLayout(w); info=QLabel('Flexible process flow. Move Up/Down changes route order. Warning and Critical are separate H/M values.'); info.setObjectName('SubTitle'); layout.addWidget(info); btnrow=QHBoxLayout()
        for text,fn in [('ADD',self.add_process),('REMOVE',self.remove_process),('MOVE UP',self.move_process_up),('MOVE DOWN',self.move_process_down),('FETCH TABLE COLUMNS',self.fetch_columns)]: b=QPushButton(text); b.clicked.connect(fn); btnrow.addWidget(b)
        btnrow.addStretch(); layout.addLayout(btnrow); self.process_table=QTableWidget(); self.process_table.setColumnCount(9); self.process_table.setHorizontalHeaderLabels(['Enabled','Process','Mode','Warn H','Warn M','Crit H','Crit M','Check-In Cols','Check-Out Cols']); self.load_process_table(); self.process_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Interactive); self.process_table.horizontalHeader().setDefaultSectionSize(115); layout.addWidget(self.process_table,4); layout.addWidget(QLabel('Available DB Columns from dbo.ETL_Laser')); self.column_list=QListWidget(); self.column_list.setMaximumHeight(140); layout.addWidget(self.column_list); hint=QLabel('DB columns moved here to keep process flow compact. Mapping columns are comma-separated.'); hint.setObjectName('SubTitle'); layout.addWidget(hint); return w
    def load_process_table(self):
        stages=self.process_flow.get('stages',[]); self.process_table.setRowCount(len(stages))
        for r,st in enumerate(stages):
            warn=int(float(st.get('warning_minutes',0) or 0)); crit=int(float(st.get('critical_minutes',0) or 0)); vals=['YES' if st.get('enabled',True) else 'NO',st.get('name',''),st.get('mode','start_end'),str(warn//60),str(warn%60),str(crit//60),str(crit%60),','.join(st.get('checkin_cols',[])),','.join(st.get('checkout_cols',[]))]
            for c,v in enumerate(vals): self.process_table.setItem(r,c,QTableWidgetItem(v))
    def item_text(self,t,r,c):
        item=t.item(r,c); return item.text().strip() if item else ''
    def read_process_table(self):
        old=self.process_flow.get('stages',[]); stages=[]
        for r in range(self.process_table.rowCount()):
            name=self.item_text(self.process_table,r,1)
            if not name: continue
            base=old[r].copy() if r<len(old) else {'unit_cols':[],'lot_cols':[],'tray_cols':[],'carrier_cols':[],'machine_cols':[]}; wh=int(float(self.item_text(self.process_table,r,3) or 0)); wm=int(float(self.item_text(self.process_table,r,4) or 0)); ch=int(float(self.item_text(self.process_table,r,5) or 0)); cm=int(float(self.item_text(self.process_table,r,6) or 0)); base.update({'enabled':self.item_text(self.process_table,r,0).upper() in ['YES','Y','TRUE','1'],'name':name,'mode':self.item_text(self.process_table,r,2) or 'start_end','warning_minutes':max(0,wh*60+wm),'critical_minutes':max(0,ch*60+cm),'checkin_cols':[x.strip() for x in self.item_text(self.process_table,r,7).split(',') if x.strip()],'checkout_cols':[x.strip() for x in self.item_text(self.process_table,r,8).split(',') if x.strip()]}); stages.append(base)
        self.process_flow['stages']=stages
    def add_process(self):
        self.process_table.insertRow(self.process_table.rowCount()); r=self.process_table.rowCount()-1
        for c,v in enumerate(['YES','NEW_PROCESS','start_end','0','30','1','0','','']): self.process_table.setItem(r,c,QTableWidgetItem(v))
    def remove_process(self):
        r=self.process_table.currentRow()
        if r>=0: self.process_table.removeRow(r)
    def swap_rows(self,a,b):
        for c in range(self.process_table.columnCount()):
            ta=self.item_text(self.process_table,a,c); tb=self.item_text(self.process_table,b,c); self.process_table.setItem(a,c,QTableWidgetItem(tb)); self.process_table.setItem(b,c,QTableWidgetItem(ta))
        old=self.process_flow.get('stages',[])
        if a<len(old) and b<len(old): old[a],old[b]=old[b],old[a]
    def move_process_up(self):
        r=self.process_table.currentRow()
        if r>0: self.swap_rows(r,r-1); self.process_table.selectRow(r-1)
    def move_process_down(self):
        r=self.process_table.currentRow()
        if 0<=r<self.process_table.rowCount()-1: self.swap_rows(r,r+1); self.process_table.selectRow(r+1)
    def fetch_columns(self):
        self.column_list.clear(); cols=DatabaseClient(load_db_config()).fetch_table_columns(); [self.column_list.addItem(c) for c in cols]; QMessageBox.information(self,'Table Columns',f'Fetched {len(cols)} columns from dbo.ETL_Laser.')
    def user_tab(self):
        w=QWidget(); layout=QVBoxLayout(w); self.user_list=QListWidget(); layout.addWidget(self.user_list); box=QGroupBox('Create / Delete User'); form=QFormLayout(box); self.new_emp=QLineEdit(); self.new_name=QLineEdit(); self.new_password=QLineEdit(); self.new_password.setEchoMode(QLineEdit.EchoMode.Password); self.new_role=QComboBox(); self.new_role.addItems(ROLES); add=QPushButton('ADD / UPDATE USER'); add.clicked.connect(self.add_user); delete=QPushButton('DELETE SELECTED USER'); delete.clicked.connect(self.delete_user); form.addRow('Emp ID',self.new_emp); form.addRow('Name',self.new_name); form.addRow('Password',self.new_password); form.addRow('Role',self.new_role); form.addRow(add); form.addRow(delete); layout.addWidget(box); self.refresh_users(); return w
    def theme_tab(self):
        w=QWidget(); f=QFormLayout(w); self.theme_combo=QComboBox(); self.theme_combo.addItems(['dark','light']); self.theme_combo.setCurrentText(self.alarm_cfg.get('theme','dark')); f.addRow('Theme Mode',self.theme_combo); return w
    def alarm_sound_tab(self):
        w=QWidget(); f=QFormLayout(w); self.sound_enabled=QCheckBox('Enable looping alarm sound'); self.sound_enabled.setChecked(bool(self.alarm_cfg.get('sound_enabled',True))); sounds=list_windows_sounds(); self.warning_sound=QComboBox(); self.warning_sound.addItems(sounds); self.critical_sound=QComboBox(); self.critical_sound.addItems(sounds); self.warning_sound.setCurrentText(self.alarm_cfg.get('warning_sound','Beep') if self.alarm_cfg.get('warning_sound','Beep') in sounds else 'Beep'); self.critical_sound.setCurrentText(self.alarm_cfg.get('critical_sound','Beep') if self.alarm_cfg.get('critical_sound','Beep') in sounds else 'Beep'); pw=QPushButton('PLAY WARNING SOUND'); pw.clicked.connect(lambda:self.sound_player.play_once(self.warning_sound.currentText(),False)); pc=QPushButton('PLAY CRITICAL SOUND'); pc.clicked.connect(lambda:self.sound_player.play_once(self.critical_sound.currentText(),True)); stop=QPushButton('STOP SOUND'); stop.clicked.connect(self.sound_player.stop); f.addRow(self.sound_enabled); f.addRow('Warning Sound',self.warning_sound); f.addRow('Critical Sound',self.critical_sound); f.addRow(pw); f.addRow(pc); f.addRow(stop); return w
    def machine_tab(self):
        w=QWidget(); l=QVBoxLayout(w); self.machine_list=QListWidget(); l.addWidget(self.machine_list); b=QPushButton('FETCH MACHINE NAMES FROM DATABASE'); b.clicked.connect(self.fetch_machines); l.addWidget(b); return w
    def system_tab(self):
        w=QWidget(); l=QVBoxLayout(w); title=QLabel('Patch and Version History'); title.setObjectName('Title'); l.addWidget(title); hist=QTextEdit(); hist.setReadOnly(True); hist.setPlainText(PATCH_HISTORY); l.addWidget(hist); return w
    def refresh_users(self): self.user_list.clear(); self.user_list.addItem(f'{ADMIN_EMP_ID} | {ADMIN_NAME} | admin | BUILT-IN PROTECTED'); [self.user_list.addItem(f'{e} | {n} | {r}') for e,n,r in self.user_manager.list_users()]
    def add_user(self):
        try:
            if not self.new_emp.text().strip() or not self.new_name.text().strip() or not self.new_password.text(): QMessageBox.warning(self,'Validation','Enter Emp ID, Name and password.'); return
            ok,msg=self.user_manager.add_user(self.new_emp.text(),self.new_name.text(),self.new_password.text(),self.new_role.currentText()); self.refresh_users(); QMessageBox.information(self,'User',msg if ok else 'Failed: '+msg)
        except Exception as e: log_error(str(e)); QMessageBox.critical(self,'User Error',str(e))
    def delete_user(self):
        item=self.user_list.currentItem()
        if not item: return
        emp=item.text().split('|')[0].strip()
        if emp==ADMIN_EMP_ID: QMessageBox.warning(self,'Protected User','Built-in admin cannot be deleted.'); return
        ok,msg=self.user_manager.delete_user(emp); self.refresh_users(); QMessageBox.information(self,'User',msg if ok else 'Failed: '+msg)
    def fetch_machines(self):
        try: self.machine_list.clear(); [self.machine_list.addItem(m) for m in DatabaseClient(load_db_config()).fetch_machine_names()]
        except Exception as e: log_error(str(e)); QMessageBox.critical(self,'Machine Fetch Error',str(e))
    def test_db(self):
        cfg={k:v.text() for k,v in self.db_fields.items()}; cfg['poll_seconds']=int(cfg.get('poll_seconds') or 10); cfg['top_rows']=int(cfg.get('top_rows') or 1000); cfg['lookback_hours']=int(cfg.get('lookback_hours') or 24); ok,msg=DatabaseClient(cfg).test_connection(); QMessageBox.information(self,'Connection Test',msg if ok else 'Failed: '+msg)
    def save_all(self):
        try:
            cfg={k:v.text() for k,v in self.db_fields.items()}; cfg['poll_seconds']=int(cfg.get('poll_seconds') or 10); cfg['top_rows']=int(cfg.get('top_rows') or 1000); cfg['lookback_hours']=int(cfg.get('lookback_hours') or 24); save_json(DB_CONFIG,cfg); self.read_process_table(); save_process_flow(self.process_flow); self.alarm_cfg.update({'theme':self.theme_combo.currentText(),'warning_sound':self.warning_sound.currentText(),'critical_sound':self.critical_sound.currentText(),'sound_enabled':self.sound_enabled.isChecked()}); save_json(ALARM_CONFIG,self.alarm_cfg); app=QApplication.instance();
            if app: app.setStyleSheet(LIGHT_STYLE if self.alarm_cfg['theme']=='light' else DARK_STYLE)
            QMessageBox.information(self,'Saved','Settings saved. Process flow changes apply on next polling/live refresh.')
        except Exception as e: log_error(str(e)); QMessageBox.critical(self,'Save Error',str(e))
    def closeEvent(self,event):
        try: self.sound_player.stop()
        except Exception: pass
        event.accept()
