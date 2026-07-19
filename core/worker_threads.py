from PyQt6.QtCore import QThread, pyqtSignal
from .db import DatabaseClient
from .analysis_engine import AnalysisEngine
from .config_manager import load_db_config, load_stage_settings
from .logger import log_error
class DbPollWorker(QThread):
    data_ready=pyqtSignal(list,dict,dict); error=pyqtSignal(str)
    def __init__(self,parent=None): super().__init__(parent); self.running=True
    def stop(self): self.running=False; self.wait(3000)
    def run(self):
        while self.running:
            try:
                db_cfg=load_db_config(); st_cfg=load_stage_settings(); rows=DatabaseClient(db_cfg).fetch_latest_rows(db_cfg.get('top_rows',1000)); eng=AnalysisEngine(st_cfg); records=eng.normalize(rows); kpis=eng.kpis(records); s,m,t,h=eng.issue_summary(records); self.data_ready.emit(records,kpis,{'stage':s,'machine':m,'top_issue':t,'hotspot':h})
            except Exception as e: log_error(f'Poll worker error: {e}'); self.error.emit(str(e))
            self.msleep(int(load_db_config().get('poll_seconds',10))*1000)
