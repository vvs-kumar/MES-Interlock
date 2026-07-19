import os
from PyQt6.QtWidgets import QLabel, QFrame, QVBoxLayout
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt
ROOT=os.path.dirname(os.path.dirname(__file__)); LOGO_PATH=os.path.join(ROOT,'resources','logo','tsat.png')
class LogoLabel(QLabel):
    def __init__(self,size=90):
        super().__init__(); self.setAlignment(Qt.AlignmentFlag.AlignCenter); self.setFixedHeight(size)
        if os.path.exists(LOGO_PATH): self.setPixmap(QPixmap(LOGO_PATH).scaled(size*2,size,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
        else: self.setText('TSAT'); self.setStyleSheet('font-size:24pt;font-weight:800;color:#42a5f5;background:#171717;border-radius:12px;')
class KpiCard(QFrame):
    def __init__(self,name,color='#42a5f5'):
        super().__init__(); lay=QVBoxLayout(self); lay.setContentsMargins(14,10,14,10); self.value=QLabel('0'); self.value.setObjectName('KpiValue'); self.value.setStyleSheet(f'color:{color};'); self.label=QLabel(name); self.label.setObjectName('KpiName'); lay.addWidget(self.value); lay.addWidget(self.label)
    def set_value(self,v): self.value.setText(str(v))
