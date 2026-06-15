"""Export page."""
import os
import shutil
from datetime import datetime
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                                QFileDialog, QLabel, QPushButton,
                                QFrame, QMessageBox)
from app.services.export_service import export_to_excel
from app.data.models import StudentProfile

CARD_STYLE = """
QFrame#card {
    background: white; border: 1px solid #e2e8f0;
    border-radius: 12px; padding: 16px;
}
"""

BTN_STYLE = """
QPushButton#primary {
    background-color: #2B579A; color: white; border: none;
    border-radius: 6px; padding: 8px 20px; font-size: 13px; font-weight: bold;
}
QPushButton#primary:hover { background-color: #1e429f; }
"""


class ExportPage(QWidget):
    def __init__(self):
        super().__init__()
        self._recs = None
        self._profile = None

        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        title = QLabel('📋 志愿表导出')
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #1e293b;")
        layout.addWidget(title)

        desc = QLabel(
            '将志愿推荐结果导出为 Excel 文件，方便打印和线下分析。\n'
            '导出前请先在"志愿推荐"页面完成推荐查询。'
        )
        desc.setStyleSheet("font-size: 13px; color: #475569;")
        desc.setWordWrap(True)
        layout.addWidget(desc)

        card = QFrame()
        card.setObjectName('card')
        card.setStyleSheet(CARD_STYLE)
        card_layout = QVBoxLayout(card)

        sub_title = QLabel('导出志愿推荐表')
        sub_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #1e293b;")
        card_layout.addWidget(sub_title)

        note = QLabel(
            '将推荐结果导出为带格式的 Excel 文件，包含冲/稳/保分层、'
            '学历绑定分析和个性化推荐理由。'
        )
        note.setStyleSheet("font-size: 13px; color: #475569;")
        note.setWordWrap(True)
        card_layout.addWidget(note)

        btn_row = QHBoxLayout()
        self.export_btn = QPushButton('导出 Excel')
        self.export_btn.setObjectName('primary')
        self.export_btn.setStyleSheet(BTN_STYLE)
        self.export_btn.clicked.connect(self._on_export)
        btn_row.addWidget(self.export_btn)
        btn_row.addStretch()
        card_layout.addLayout(btn_row)

        self.status_label = QLabel('')
        self.status_label.setStyleSheet("font-size: 13px; color: #059669;")
        card_layout.addWidget(self.status_label)
        layout.addWidget(card)
        layout.addStretch()

    def set_recommendations(self, recs: list, profile: StudentProfile):
        self._recs = recs
        self._profile = profile
        count = len(recs) if recs else 0
        self.status_label.setText(f'已接收 {count} 条推荐结果，点击按钮导出')

    def _on_export(self):
        if not self._recs:
            QMessageBox.warning(self, '无数据', '请先在"志愿推荐"页面生成推荐结果')
            return
        if self._profile is None:
            QMessageBox.critical(self, '错误', '考生信息丢失')
            return

        path, _ = QFileDialog.getSaveFileName(
            self, '保存志愿表', '河南高考志愿推荐.xlsx',
            'Excel 文件 (*.xlsx)'
        )
        if not path:
            return

        try:
            export_to_excel(self._recs, self._profile, os.path.dirname(path))
            generated = os.path.join(
                os.path.dirname(path),
                f'河南高考志愿推荐_{datetime.now().strftime("%Y%m%d_%H%M%S")}.xlsx'
            )
            if os.path.exists(generated) and os.path.abspath(generated) != os.path.abspath(path):
                shutil.move(generated, path)
            self.status_label.setText(f'已导出: {path}')
            QMessageBox.information(self, '导出成功', f'文件已保存至 {path}')
        except Exception as e:
            QMessageBox.critical(self, '导出失败', str(e))
