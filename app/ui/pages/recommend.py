"""Recommendation page with 冲稳保 results."""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                                QTableWidgetItem, QHeaderView, QLabel,
                                QComboBox, QLineEdit, QPushButton,
                                QTableWidget, QFrame, QMessageBox)
from PySide6.QtCore import Signal
from app.data.models import StudentProfile
from app.services.score_service import score_to_rank
from app.services.recommend_engine import get_recommendations

CARD_STYLE = """
QFrame#card {
    background: white; border: 1px solid #e2e8f0;
    border-radius: 12px; padding: 16px;
}
"""

BTN_STYLE = """
QPushButton#primary {
    background-color: #2B579A; color: white; border: none;
    border-radius: 6px; padding: 8px 16px; font-size: 13px; font-weight: bold;
}
QPushButton#primary:hover { background-color: #1e429f; }
"""

INPUT_STYLE = """
QLineEdit, QComboBox {
    border: 1px solid #cbd5e1; border-radius: 6px;
    padding: 6px 10px; font-size: 13px; background: white;
}
QComboBox::drop-down { border: none; padding-right: 8px; }
"""

TABLE_STYLE = """
QTableWidget { border: 1px solid #e2e8f0; gridline-color: #f1f5f9; }
QHeaderView::section { background: #f8fafc; padding: 6px; border: none;
    border-bottom: 2px solid #e2e8f0; font-weight: bold; }
"""


class RecommendPage(QWidget):
    export_requested = Signal(list, StudentProfile)

    def __init__(self):
        super().__init__()
        self._last_recs = None
        self._last_profile = None
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        title = QLabel('🎯 志愿推荐 (冲稳保)')
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #1e293b;")
        layout.addWidget(title)

        card = QFrame()
        card.setObjectName('card')
        card.setStyleSheet(CARD_STYLE)
        card_layout = QVBoxLayout(card)

        # Row 1: score + year + category
        row1 = QHBoxLayout()
        self.score_input = self._labeled_input(row1, '分数:', '输入高考分数', is_edit=True)
        row1.addWidget(QLabel('年份:'))
        self.year_combo = QComboBox()
        self.year_combo.setStyleSheet(INPUT_STYLE)
        self.year_combo.addItems(['2024', '2025'])
        self.year_combo.setCurrentText('2025')
        row1.addWidget(self.year_combo)
        row1.addWidget(QLabel('选科:'))
        self.cat_combo = QComboBox()
        self.cat_combo.setStyleSheet(INPUT_STYLE)
        self.cat_combo.addItems(['物理类', '历史类'])
        row1.addWidget(self.cat_combo)
        card_layout.addLayout(row1)

        # Row 2: city + major
        row2 = QHBoxLayout()
        self.city_input = self._labeled_input(row2, '偏好城市:', '如: 郑州,北京,武汉 (可选)', is_edit=True)
        self.major_input = self._labeled_input(row2, '偏好专业:', '如: 计算机,临床 (可选)', is_edit=True)
        card_layout.addLayout(row2)

        # Row 3: income + level + buttons
        row3 = QHBoxLayout()
        self.income_combo = self._labeled_input(row3, '家庭条件:', '', is_combo=True,
                                                 items=['中等', '较低', '富裕'])
        self.level_combo = self._labeled_input(row3, '层次偏好:', '', is_combo=True,
                                                items=['不限', '985', '211', '双一流'])

        search_btn = QPushButton('开始推荐')
        search_btn.setObjectName('primary')
        search_btn.setStyleSheet(BTN_STYLE)
        search_btn.clicked.connect(self._on_search)
        row3.addWidget(search_btn)

        export_btn = QPushButton('导出结果')
        export_btn.setObjectName('primary')
        export_btn.setStyleSheet(BTN_STYLE)
        export_btn.clicked.connect(self._on_export)
        row3.addWidget(export_btn)
        row3.addStretch()
        card_layout.addLayout(row3)
        layout.addWidget(card)

        self.result_table = QTableWidget()
        self.result_table.setColumnCount(9)
        self.result_table.setHorizontalHeaderLabels([
            '梯度', '院校', '专业', '层次', '城市',
            '去年最低分', '去年最低位次', '学历绑定', '推荐理由'
        ])
        self.result_table.horizontalHeader().setSectionResizeMode(8, QHeaderView.Stretch)
        self.result_table.setStyleSheet(TABLE_STYLE)
        layout.addWidget(self.result_table)
        layout.addStretch()

    def _labeled_input(self, row, label_text, placeholder, is_edit=False, is_combo=False, items=None):
        lbl = QLabel(label_text)
        lbl.setStyleSheet("font-size: 13px; color: #475569;")
        row.addWidget(lbl)
        if is_edit:
            widget = QLineEdit()
            widget.setStyleSheet(INPUT_STYLE)
            widget.setPlaceholderText(placeholder)
        elif is_combo:
            widget = QComboBox()
            widget.setStyleSheet(INPUT_STYLE)
            if items:
                widget.addItems(items)
        else:
            widget = None
        if widget:
            row.addWidget(widget)
        return widget

    def _on_search(self):
        try:
            score = int(self.score_input.text())
        except ValueError:
            QMessageBox.warning(self, '输入错误', '请输入有效分数')
            return

        year = int(self.year_combo.currentText())
        category = self.cat_combo.currentText()
        rank = score_to_rank(score, year, category)
        if rank is None:
            rank = int(score * 900)

        preferred_cities = tuple(c.strip() for c in self.city_input.text().split(',') if c.strip())
        preferred_majors = tuple(m.strip() for m in self.major_input.text().split(',') if m.strip())
        preferred_levels = ()
        if self.level_combo.currentText() != '不限':
            preferred_levels = (self.level_combo.currentText(),)

        profile = StudentProfile(
            score=score, rank=rank, category=category,
            family_income=self.income_combo.currentText(),
            preferred_cities=preferred_cities,
            preferred_majors=preferred_majors,
            preferred_levels=preferred_levels,
        )

        recs = get_recommendations(profile)
        if not recs:
            QMessageBox.information(self, '无结果',
                                   '未找到匹配的推荐。请先导入院校录取数据。')
            return

        self.result_table.setRowCount(len(recs))
        for i, r in enumerate(recs):
            self.result_table.setItem(i, 0, QTableWidgetItem(r.category))
            self.result_table.setItem(i, 1, QTableWidgetItem(r.school_name))
            self.result_table.setItem(i, 2, QTableWidgetItem(r.major_name))
            self.result_table.setItem(i, 3, QTableWidgetItem(r.school_level))
            self.result_table.setItem(i, 4, QTableWidgetItem(r.city))
            self.result_table.setItem(i, 5, QTableWidgetItem(str(r.last_year_score)))
            self.result_table.setItem(i, 6, QTableWidgetItem(str(r.last_year_rank)))
            self.result_table.setItem(i, 7, QTableWidgetItem(f"{r.degree_binding}分"))
            self.result_table.setItem(i, 8, QTableWidgetItem(r.reason))

        self._last_recs = recs
        self._last_profile = profile

        chong = sum(1 for r in recs if r.category == '冲')
        wen = sum(1 for r in recs if r.category == '稳')
        bao = sum(1 for r in recs if r.category == '保')
        QMessageBox.information(self, '推荐完成',
                               f'共 {len(recs)} 条: 冲{chong}条 稳{wen}条 保{bao}条')

    def _on_export(self):
        if self._last_recs and self._last_profile:
            self.export_requested.emit(self._last_recs, self._last_profile)
        else:
            QMessageBox.warning(self, '无数据', '请先生成推荐结果')
