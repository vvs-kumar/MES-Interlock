from datetime import datetime, timezone, timedelta
from .logger import log_error
from .process_flow import load_process_flow, enabled_stages
IST=timezone(timedelta(hours=5, minutes=30))
DATE_FORMATS=['%Y-%m-%d %H:%M:%S.%f','%Y-%m-%d %H:%M:%S','%Y-%m-%dT%H:%M:%S.%f','%Y-%m-%dT%H:%M:%S','%H:%M:%S %m/%d/%Y','%d-%m-%Y %H:%M:%S','%d/%m/%Y %H:%M:%S']
def parse_dt(value,column=''):
    try:
        if value is None or value=='': return None
        if isinstance(value, datetime): dt=value
        else:
            text=str(value).strip().replace('Z','')
            if '.' in text:
                a,b=text.split('.',1); text=a+'.'+''.join(ch for ch in b if ch.isdigit())[:6]
            dt=None
            for fmt in DATE_FORMATS:
                try: dt=datetime.strptime(text,fmt); break
                except Exception: pass
            if dt is None:
                try: dt=datetime.fromisoformat(text)
                except Exception: return None
        if dt.tzinfo: return dt.astimezone(timezone.utc)
        return dt.replace(tzinfo=timezone.utc) if column=='insertion_timestamp' else dt.replace(tzinfo=IST).astimezone(timezone.utc)
    except Exception as e: log_error(f'parse_dt failed {column}: {e}'); return None
def display_dt(dt): return dt.astimezone(IST).strftime('%Y-%m-%d %H:%M:%S IST') if dt else '-'
def fmt_elapsed(seconds):
    seconds=max(0,int(seconds)); h=seconds//3600; m=(seconds%3600)//60; s=seconds%60; return f'{h:02d}:{m:02d}:{s:02d}'
def first_value(row,cols):
    for c in cols or []:
        v=row.get(c)
        if v not in (None,''): return str(v)
    return '-'
def has_any(row,cols): return any(row.get(c) not in (None,'') for c in (cols or []))
def best_dt(row,cols):
    out=None
    for c in cols or []:
        dt=parse_dt(row.get(c),c)
        if dt and (out is None or dt>out): out=dt
    return out
class AnalysisEngine:
    def __init__(self,settings=None):
        self.settings=settings or {}; self.flow=load_process_flow(); self.stages=enabled_stages(self.flow)
    def next_stage_name(self,idx):
        for j in range(idx+1,len(self.stages)):
            if self.stages[j].get('enabled',True): return self.stages[j].get('name','COMPLETED')
        return 'COMPLETED'
    def stage_presence(self,row,stage):
        cols=[]
        for k in ['unit_cols','lot_cols','tray_cols','carrier_cols','machine_cols','checkin_cols','checkout_cols']: cols.extend(stage.get(k,[]) or [])
        # Do not count insertion_timestamp as process presence
        cols=[c for c in cols if c!='insertion_timestamp']
        return has_any(row,cols)
    def stage_mark(self,row,st):
        mode=st.get('mode','start_end'); checkin=best_dt(row,st.get('checkin_cols',[])); checkout=best_dt(row,st.get('checkout_cols',[])); present=self.stage_presence(row,st)
        if mode=='presence_complete': return present, checkin or checkout
        if mode=='event_complete': return bool(checkin or present), checkin
        return bool(checkin or checkout or present), checkout or checkin
    def latest_stage_state(self,row):
        marks=[]
        for idx,st in enumerate(self.stages):
            present,dt=self.stage_mark(row,st)
            if present: marks.append((idx,st,dt))
        if not marks: return (-1,'UNKNOWN','UNKNOWN','UNKNOWN',parse_dt(row.get('insertion_timestamp'),'insertion_timestamp'),{},'unknown',None)
        latest_idx,latest_st,latest_dt=max(marks,key=lambda x:x[0])
        # skipped detection: a later stage exists while any earlier enabled stage has no evidence
        missing=[]
        for idx in range(0,latest_idx):
            st=self.stages[idx]; present,_=self.stage_mark(row,st)
            if not present: missing.append(st.get('name','UNKNOWN'))
        if missing:
            return (latest_idx, latest_st.get('name','UNKNOWN'), 'TRACK_MISS', 'SKIPPED: '+', '.join(missing), latest_dt or parse_dt(row.get('insertion_timestamp'),'insertion_timestamp'), latest_st, 'skipped', missing)
        mode=latest_st.get('mode','start_end'); name=latest_st.get('name','UNKNOWN'); next_name=self.next_stage_name(latest_idx)
        checkin=best_dt(row,latest_st.get('checkin_cols',[])); checkout=best_dt(row,latest_st.get('checkout_cols',[]))
        if mode=='presence_complete': return (latest_idx,name,'COMPLETED','COMPLETED', latest_dt or parse_dt(row.get('insertion_timestamp'),'insertion_timestamp'), latest_st,'presence',None)
        if mode=='event_complete': return (latest_idx,name,'WAITING',next_name, checkin or latest_dt, latest_st,'event',None)
        if checkout: return (latest_idx,name,'WAITING',next_name, checkout, latest_st,'checkout',None)
        if checkin: return (latest_idx,name,'WIP',f'{name}_END', checkin, latest_st,'checkin',None)
        return (latest_idx,name,'UNKNOWN',next_name,latest_dt,latest_st,'unknown',None)
    def row_identity(self,row):
        for st in reversed(self.stages):
            v=first_value(row,st.get('unit_cols',[]))
            if v!='-': return v
        for k in ['AVI_OQC_unit_id','AVI_IPQC_unit_id','AVI_IQC_unit_id','EVO_LASER_UNIT_ID','REEL_TO_TRAY_STI_UNIT_ID','DETACH3_Carrier_ID']:
            if row.get(k): return str(row.get(k))
        return str(row.get('id',''))
    def lot_or_tray(self,row):
        for st in reversed(self.stages):
            for key in ['lot_cols','tray_cols','carrier_cols']:
                v=first_value(row,st.get(key,[]))
                if v!='-': return v
        return '-'
    def machine(self,row,stage): return first_value(row,stage.get('machine_cols',[]))
    def normalize(self,rows):
        out=[]; now=datetime.now(timezone.utc)
        for r in rows:
            try:
                idx,stage_name,state,next_stage,alarm_dt,stage_cfg,source,missing=self.latest_stage_state(r)
                warn=float(stage_cfg.get('warning_minutes',0) or 0); critical=float(stage_cfg.get('critical_minutes',0) or 0); age_sec=max(0,(now-alarm_dt).total_seconds()) if alarm_dt else None
                if state=='TRACK_MISS': status='CRITICAL'
                elif not stage_cfg.get('enabled',True): status='DISABLED'
                elif state=='COMPLETED' or next_stage=='COMPLETED': status='COMPLETED'
                elif age_sec is None: status='UNKNOWN'
                elif critical>0 and age_sec>=critical*60: status='CRITICAL'
                elif warn>0 and age_sec>=warn*60: status='WARNING'
                else: status='OK'
                lot=self.lot_or_tray(r)
                out.append({'ID':r.get('id'),'Unit/Build':self.row_identity(r),'Lot/Tray':lot,'Current Stage':stage_name,'Current Station State':state,'Expected Next':next_stage,'Machine':self.machine(r,stage_cfg),'Last Timestamp':display_dt(alarm_dt),'Last Timestamp UTC':alarm_dt.isoformat() if alarm_dt else '', 'Age':fmt_elapsed(age_sec or 0),'Age Min':round((age_sec or 0)/60,1),'Warning':fmt_elapsed(warn*60),'Warning Min':warn,'Limit':fmt_elapsed(critical*60),'Limit Min':critical,'Status':status,'Track Miss':', '.join(missing) if missing else '','Alarm Key':f"{status}_{stage_name}_{lot}_{next_stage}",'Raw':r})
            except Exception as e: log_error(f'normalize row failed: {e}')
        return out
    def kpis(self,records):
        total=len(records); ok=sum(1 for r in records if r['Status'] in ('OK','COMPLETED')); warn=sum(1 for r in records if r['Status']=='WARNING'); crit=sum(1 for r in records if r['Status']=='CRITICAL'); rate=round((ok/total)*100,2) if total else 0
        return {'GOOD':ok,'NG':crit,'WARNING':warn,'YIELD':rate,'TOTAL':total}
    def issue_summary(self,records):
        by_stage={}; by_machine={}
        for r in records:
            if r['Status'] in ('WARNING','CRITICAL'):
                by_stage[r['Current Stage']]=by_stage.get(r['Current Stage'],0)+1; by_machine[r['Machine']]=by_machine.get(r['Machine'],0)+1
        top=max(by_stage.items(),key=lambda x:x[1])[0] if by_stage else 'No critical station'; hot=max(by_machine.items(),key=lambda x:x[1])[0] if by_machine else '-'
        return by_stage,by_machine,top,hot
