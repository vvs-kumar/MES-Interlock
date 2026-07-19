import logging, os
from logging.handlers import RotatingFileHandler
LOG_DIR=os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs'); os.makedirs(LOG_DIR, exist_ok=True)
LOG_FILE=os.path.join(LOG_DIR,'app.log')
def get_logger(name='ETL_Laser_Alarm'):
    logger=logging.getLogger(name)
    if logger.handlers: return logger
    logger.setLevel(logging.INFO)
    fmt=logging.Formatter('%(asctime)s %(levelname)s %(name)s %(message)s')
    fh=RotatingFileHandler(LOG_FILE,maxBytes=2_000_000,backupCount=5,encoding='utf-8'); fh.setFormatter(fmt)
    sh=logging.StreamHandler(); sh.setFormatter(fmt)
    logger.addHandler(fh); logger.addHandler(sh); return logger
logger=get_logger()
def log_error(message): logger.error(message, exc_info=True)
