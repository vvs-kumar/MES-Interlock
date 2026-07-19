import os, threading, time
from .logger import log_error
try:
    import winsound
except Exception:
    winsound=None

def sound_name_from_path(path):
    return 'Beep' if path=='Beep' else os.path.splitext(os.path.basename(path))[0]

def sound_catalog():
    catalog={'Beep':'Beep'}
    try:
        media=os.path.join(os.environ.get('WINDIR','C:\\Windows'),'Media')
        if os.path.isdir(media):
            for f in sorted(os.listdir(media)):
                if f.lower().endswith('.wav'):
                    name=sound_name_from_path(f)
                    catalog[name]=os.path.join(media,f)
    except Exception as e:
        log_error(f'sound_catalog failed: {e}')
    return catalog

def list_windows_sounds():
    return list(sound_catalog().keys())

def resolve_sound(name):
    return sound_catalog().get(name,'Beep')

class AlarmSoundPlayer:
    def __init__(self):
        self._stop=threading.Event(); self._thread=None
    def start(self,sound='Beep',critical=False):
        self.stop(); self._stop.clear(); self._thread=threading.Thread(target=self._loop,args=(sound,critical),daemon=True); self._thread.start()
    def play_once(self,sound='Beep',critical=False):
        try:
            p=resolve_sound(sound)
            if winsound:
                if p!='Beep' and os.path.exists(p): winsound.PlaySound(p,winsound.SND_FILENAME|winsound.SND_ASYNC)
                else: winsound.Beep(1600 if critical else 900, 700 if critical else 350)
        except Exception as e: log_error(f'play_once failed: {e}')
    def _loop(self,sound,critical):
        while not self._stop.is_set():
            try:
                p=resolve_sound(sound)
                if winsound:
                    if p!='Beep' and os.path.exists(p):
                        winsound.PlaySound(p,winsound.SND_FILENAME|winsound.SND_ASYNC); time.sleep(2.0)
                    else:
                        winsound.Beep(1600 if critical else 900, 700 if critical else 350); time.sleep(0.25)
                else: time.sleep(1.0)
            except Exception as e:
                log_error(f'alarm sound failed: {e}'); time.sleep(1.0)
    def stop(self):
        try:
            self._stop.set()
            if winsound: winsound.PlaySound(None,winsound.SND_PURGE)
        except Exception as e: log_error(f'stop sound failed: {e}')
