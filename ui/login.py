from PyQt6.QtWidgets import QDialog,QVBoxLayout,QLabel,QLineEdit,QPushButton,QMessageBox
from PyQt6.QtCore import Qt
from .widgets import LogoLabel
from core.user_manager import UserManager

class LoginDialog(QDialog):
    def __init__(self):
        super().__init__(); self.role='view'; self.emp_id=''; self.username=''; self.name=''
        self.setWindowTitle('ETL Laser Alarm Login'); self.setFixedSize(420,360)
        lay=QVBoxLayout(self); lay.setContentsMargins(32,24,32,24); lay.setSpacing(14)
        lay.addWidget(LogoLabel(80))
        title=QLabel('Login'); title.setObjectName('Title'); title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub=QLabel('Live ETL Laser Alarm System'); sub.setObjectName('SubTitle'); sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.user=QLineEdit(); self.user.setPlaceholderText('Emp ID')
        self.pwd=QLineEdit(); self.pwd.setPlaceholderText('Password'); self.pwd.setEchoMode(QLineEdit.EchoMode.Password)
        btn=QPushButton('LOGIN'); btn.clicked.connect(self.try_login)
        for x in [title,sub,self.user,self.pwd,btn]: lay.addWidget(x)
        lay.addStretch()
    def try_login(self):
        ok, rec=UserManager().authenticate(self.user.text(), self.pwd.text())
        if ok:
            self.emp_id=rec['emp_id']; self.username=rec['name']; self.name=rec['name']; self.role=rec['role']; self.accept()
        else:
            QMessageBox.warning(self,'Login Failed','Invalid Emp ID or password.')
