import csv, os, json
from datetime import datetime
from .logger import log_error
EXPORT_DIR=os.path.join(os.path.dirname(os.path.dirname(__file__)),'exports'); os.makedirs(EXPORT_DIR, exist_ok=True)
class ExportEngine:
    def export_csv(self, records, path=None):
        try:
            if not records: return False,'No records to export'
            path=path or os.path.join(EXPORT_DIR,f'etl_laser_export_{datetime.now().strftime("%Y%m%d_%H%M%S")}.csv')
            keys=[k for k in records[0].keys() if k!='Raw']
            with open(path,'w',newline='',encoding='utf-8') as f:
                w=csv.DictWriter(f,fieldnames=keys); w.writeheader(); [w.writerow({k:r.get(k,'') for k in keys}) for r in records]
            return True,path
        except Exception as e: log_error(f'CSV export failed: {e}'); return False,str(e)
