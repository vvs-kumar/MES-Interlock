from PyQt6.QtWidgets import *
from collections import Counter
class ReportsWindow(QDialog):
    def __init__(self,records,parent=None):
        super().__init__(parent); self.setWindowTitle('Reports'); self.resize(900,600); lay=QVBoxLayout(self); title=QLabel('Executive Dashboard - Alarm Summary'); title.setObjectName('Title'); lay.addWidget(title); table=QTableWidget(); lay.addWidget(table); rows=[(s,st,c) for (s,st),c in Counter((r.get('Current Stage'),r.get('Status')) for r in (records or [])).items()]; table.setRowCount(len(rows)); table.setColumnCount(3); table.setHorizontalHeaderLabels(['Stage','Status','Count'])
        for i,(s,st,c) in enumerate(rows): table.setItem(i,0,QTableWidgetItem(str(s))); table.setItem(i,1,QTableWidgetItem(str(st))); table.setItem(i,2,QTableWidgetItem(str(c)))
        table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); b=QPushButton('CLOSE'); b.clicked.connect(self.accept); lay.addWidget(b)
