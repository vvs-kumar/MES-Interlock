import os
import json
from .logger import log_error, logger

ROOT=os.path.dirname(os.path.dirname(__file__))
PERF_CONFIG=os.path.join(ROOT,'config','performance_settings.json')
DEFAULT_PERFORMANCE_SETTINGS={
    'version':'2.4',
    'target_cpu_percent':30,
    'ui_live_tick_ms':2000,
    'table_refresh_ms':3000,
    'analysis_refresh_ms':2000,
    'alarm_check_ms':1000,
    'max_display_rows':2000,
    'raw_row_limit':200,
    'raw_col_limit':160,
    'enable_adaptive_throttle':True,
    'heavy_render_ms_threshold':700,
    'max_ui_live_tick_ms':5000,
    'min_ui_live_tick_ms':1000
}

def load_performance_settings():
    try:
        if not os.path.exists(PERF_CONFIG):
            save_performance_settings(DEFAULT_PERFORMANCE_SETTINGS)
            return dict(DEFAULT_PERFORMANCE_SETTINGS)
        with open(PERF_CONFIG,'r',encoding='utf-8') as f:
            data=json.load(f)
        out=dict(DEFAULT_PERFORMANCE_SETTINGS)
        out.update(data or {})
        return out
    except Exception as e:
        log_error(f'load_performance_settings failed: {e}')
        return dict(DEFAULT_PERFORMANCE_SETTINGS)

def save_performance_settings(data):
    try:
        os.makedirs(os.path.dirname(PERF_CONFIG), exist_ok=True)
        out=dict(DEFAULT_PERFORMANCE_SETTINGS)
        out.update(data or {})
        with open(PERF_CONFIG,'w',encoding='utf-8') as f:
            json.dump(out,f,indent=4)
        logger.info('Performance settings saved')
        return True
    except Exception as e:
        log_error(f'save_performance_settings failed: {e}')
        return False

def clamp_int(value, minimum, maximum, default):
    try:
        v=int(value)
    except Exception:
        return default
    return max(minimum, min(maximum, v))
