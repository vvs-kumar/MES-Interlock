import json, os
from .logger import log_error, logger
ROOT=os.path.dirname(os.path.dirname(__file__))
PROCESS_FLOW_CONFIG=os.path.join(ROOT,'config','process_flow.json')
DEFAULT_PROCESS_FLOW={
 'version':'2.1','description':'Flexible ordered process flow. DETACH3 does not use insertion_timestamp as presence proof.',
 'stages':[
  {'name':'REEL_TO_TRAY_STI','enabled':True,'mode':'event_complete','warning_minutes':300,'critical_minutes':374,'unit_cols':['REEL_TO_TRAY_STI_UNIT_ID'],'lot_cols':['REEL_TO_TRAY_STI_LOT_NO'],'tray_cols':[],'carrier_cols':[],'machine_cols':[],'checkin_cols':['REEL_TO_TRAY_STI_TIMESTAMP'],'checkout_cols':[]},
  {'name':'EVO_LASER','enabled':True,'mode':'event_complete','warning_minutes':40,'critical_minutes':45,'unit_cols':['EVO_LASER_UNIT_ID'],'lot_cols':[],'tray_cols':['EVO_LASER_JEDEC_TRAY_ID'],'carrier_cols':[],'machine_cols':[],'checkin_cols':['EVO_LASER_EVENT_TIMESTAMP'],'checkout_cols':[]},
  {'name':'AVI_IQC','enabled':True,'mode':'start_end','warning_minutes':50,'critical_minutes':60,'unit_cols':['AVI_IQC_unit_id'],'lot_cols':['AVI_IQC_lot_no'],'tray_cols':['AVI_IQC_tray_id'],'carrier_cols':[],'machine_cols':['AVI_IQC_machine_id'],'checkin_cols':['AVI_IQC_start_time','AVI_IQC_insert_ts'],'checkout_cols':['AVI_IQC_end_time']},
  {'name':'AVI_IPQC','enabled':True,'mode':'start_end','warning_minutes':450,'critical_minutes':509,'unit_cols':['AVI_IPQC_unit_id'],'lot_cols':['AVI_IPQC_lot_no'],'tray_cols':['AVI_IPQC_tray_id'],'carrier_cols':[],'machine_cols':['AVI_IPQC_machine_id'],'checkin_cols':['AVI_IPQC_start_time','AVI_IPQC_insert_ts'],'checkout_cols':['AVI_IPQC_end_time']},
  {'name':'AVI_OQC','enabled':True,'mode':'start_end','warning_minutes':50,'critical_minutes':60,'unit_cols':['AVI_OQC_unit_id'],'lot_cols':['AVI_OQC_lot_no'],'tray_cols':['AVI_OQC_tray_id'],'carrier_cols':[],'machine_cols':['AVI_OQC_machine_id'],'checkin_cols':['AVI_OQC_start_time','AVI_OQC_insert_ts'],'checkout_cols':['AVI_OQC_end_time']},
  {'name':'DETACH3','enabled':True,'mode':'presence_complete','warning_minutes':0,'critical_minutes':0,'unit_cols':[],'lot_cols':[],'tray_cols':['DETACH3_JEDEC_Tray_ID'],'carrier_cols':['DETACH3_Carrier_ID'],'machine_cols':[],'checkin_cols':[],'checkout_cols':[]}
 ]}
def load_process_flow():
    try:
        if not os.path.exists(PROCESS_FLOW_CONFIG):
            save_process_flow(DEFAULT_PROCESS_FLOW); return DEFAULT_PROCESS_FLOW
        with open(PROCESS_FLOW_CONFIG,'r',encoding='utf-8') as f: data=json.load(f)
        if 'stages' not in data or not isinstance(data['stages'],list): return DEFAULT_PROCESS_FLOW
        # safety migration: do not allow insertion_timestamp alone to make DETACH3 present
        for st in data.get('stages',[]):
            if st.get('name','').upper()=='DETACH3':
                st['checkin_cols']=[c for c in st.get('checkin_cols',[]) if c!='insertion_timestamp']
        return data
    except Exception as e:
        log_error(f'load_process_flow failed: {e}'); return DEFAULT_PROCESS_FLOW
def save_process_flow(data):
    try:
        os.makedirs(os.path.dirname(PROCESS_FLOW_CONFIG), exist_ok=True); data['version']='2.1'
        for st in data.get('stages',[]):
            if st.get('name','').upper()=='DETACH3': st['checkin_cols']=[c for c in st.get('checkin_cols',[]) if c!='insertion_timestamp']
        with open(PROCESS_FLOW_CONFIG,'w',encoding='utf-8') as f: json.dump(data,f,indent=4)
        logger.info('Process flow saved'); return True
    except Exception as e:
        log_error(f'save_process_flow failed: {e}'); return False
def enabled_stages(data=None):
    flow=data or load_process_flow(); return [s for s in flow.get('stages',[]) if s.get('enabled',True)]
