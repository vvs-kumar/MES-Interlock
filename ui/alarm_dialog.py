from PyQt6.QtWidgets import QDialog,QVBoxLayout,QHBoxLayout,QLabel,QPushButton,QLineEdit,QMessageBox,QFormLayout,QWidget
from PyQt6.QtCore import Qt
from core.user_manager import UserManager

class AlarmDialog(QDialog):
    def __init__(self, records, sound_player=None, warning_sound='Beep', critical_sound='Beep', parent=None, current_emp_id='', current_role='view'):
        super().__init__(parent)
        self.records=records if isinstance(records,list) else [records]
        self.sound_player=sound_player
        self.cleared=False
        self.cleared_by=None
        self.current_emp_id=current_emp_id or ''
        self.current_role=current_role or 'view'
        self.session_can_clear=self.current_role in ('edit','admin')
        self.status='CRITICAL' if any(r.get('Status')=='CRITICAL' for r in self.records) else 'WARNING'
        self.setWindowTitle('LIVE PROCESS ALARM')
        self.setModal(True)
        self.resize(760,500)
        color='#D50000' if self.status=='CRITICAL' else '#FFA726'
        self.setStyleSheet(f'QDialog{{border:4px solid {color};}} QLabel#AlarmTitle{{font-size:28pt;font-weight:900;color:{color};}}')
        if self.sound_player:
            self.sound_player.start(critical_sound if self.status=='CRITICAL' else warning_sound, critical=self.status=='CRITICAL')
        lay=QVBoxLayout(self); lay.setContentsMargins(26,22,26,22); lay.setSpacing(14)
        title=QLabel('CRITICAL PROCESS DELAY' if self.status=='CRITICAL' else 'WARNING: PROCESS TIME NEAR LIMIT')
        title.setObjectName('AlarmTitle'); title.setAlignment(Qt.AlignmentFlag.AlignCenter); lay.addWidget(title)
        first=self.records[0]
        units=', '.join(str(r.get('Unit/Build')) for r in self.records[:12])
        if len(self.records)>12:
            units += f' ... +{len(self.records)-12} more'
        msg=QLabel(f"Count: {len(self.records)} unit(s)\nCommon Lot/Tray: {first.get('Lot/Tray')}\nStation: {first.get('Current Stage')}\nExpected Next: {first.get('Expected Next')}\nLongest Elapsed: {max([r.get('Age','00:00:00') for r in self.records])}\nLimit: {first.get('Limit')}\nUnits: {units}")
        msg.setAlignment(Qt.AlignmentFlag.AlignCenter); msg.setStyleSheet('font-size:13pt;'); lay.addWidget(msg)
        self.clear_as_current=False
        if self.status=='CRITICAL':
            if self.session_can_clear:
                self.clear_as_current=True
                info=QLabel(f'Current session can clear this critical alarm.\nClear as Emp ID: {self.current_emp_id} | Role: {self.current_role}')
                info.setAlignment(Qt.AlignmentFlag.AlignCenter)
                info.setStyleSheet('font-size:11pt;color:#9fb3c8;')
                lay.addWidget(info)
            else:
                auth=QWidget(); form=QFormLayout(auth)
                self.emp_id=QLineEdit(); self.emp_id.setPlaceholderText('Enter Emp ID of edit/admin user')
                self.password=QLineEdit(); self.password.setPlaceholderText('Enter password'); self.password.setEchoMode(QLineEdit.EchoMode.Password)
                form.addRow('Emp ID', self.emp_id); form.addRow('Password', self.password)
                lay.addWidget(auth)
        btns=QHBoxLayout()
        self.minbtn=QPushButton('MINIMIZE'); self.minbtn.clicked.connect(self.showMinimized)
        self.ack=QPushButton('CLEAR AS CURRENT USER' if self.status=='CRITICAL' and self.clear_as_current else 'ACKNOWLEDGE / CLEAR')
        self.ack.clicked.connect(self.try_ack)
        btns.addWidget(self.minbtn); btns.addWidget(self.ack); lay.addLayout(btns)

    def try_ack(self):
        if self.status=='CRITICAL':
            if self.clear_as_current:
                self.cleared_by={'emp_id':self.current_emp_id,'role':self.current_role}
                QMessageBox.information(self,'Critical Alarm Cleared',f"Cleared by Emp ID: {self.current_emp_id}\nRole: {self.current_role}")
            else:
                ok, rec = UserManager().authenticate_clear(self.emp_id.text(), self.password.text())
                if not ok:
                    QMessageBox.warning(self,'Edit/Admin Required','Critical alarm can be cleared only with valid Emp ID and password of an edit/admin user.')
                    return
                self.cleared_by=rec
                QMessageBox.information(self,'Critical Alarm Cleared',f"Cleared by Emp ID: {rec.get('emp_id')}\nRole: {rec.get('role')}")
        self.cleared=True
        if self.sound_player: self.sound_player.stop()
        self.accept()

    def closeEvent(self,event):
        if not self.cleared:
            event.ignore(); self.showMinimized()
        else:
            event.accept()
