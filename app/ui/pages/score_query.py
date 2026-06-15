"""Score/rank query page."""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                                QTableWidgetItem, QGroupBox, QLabel,
                                QComboBox, QLineEdit, QPushButton,
                                QTableWidget, QFrame, QMessageBox)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from app.services.score_service import (score_to_rank, get_equivalent_scores,
                                         get_batch_lines)
from app.data.database import get_conn

CARD_STYLE = """
QFrame#card {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 16px;
}
"""

BTN_STYLE = """
QPushButton#primary {
    background-color: #2B579A;
    color: white;
    border: none;
    border-radius: 6px;
    padding: 8px 20px;
    font-size: 13px;
    font-weight: bold;
}
QPushButton#primary:hover {
    background-color: #1e429f;
}
QPushButton#primary:pressed {
    background-color: #1a3a8a;
}
"""

INPUT_STYLE = """
QLineEdit, QComboBox {
    border: 1px solid #cbd5e1;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 13px;
    background: white;
}
QComboBox::drop-down {
    border: none;
    padding-right: 8px;
}
"""


class ScoreQueryPage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        title = QLabel('📊 分数线 / 位次查询')
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #1e293b;")
        layout.addWidget(title)

        # Input card
        card = QFrame()
        card.setObjectName('card')
        card.setStyleSheet(CARD_STYLE)
        card_layout = QHBoxLayout(card)

        for w in self._make_inputs():
            card_layout.addWidget(w)
        card_layout.addStretch()
        layout.addWidget(card)

        # Result group
        self.result_group = QGroupBox('查询结果')
        self.result_group.setStyleSheet(
            "QGroupBox { font-size: 14px; font-weight: bold; border: 2px solid #e2e8f0; "
            "border-radius: 8px; margin-top: 12px; padding-top: 20px; }"
            "QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 6px; }"
        )
        result_layout = QVBoxLayout(self.result_group)
        self.rank_label = QLabel('位次: --')
        self.rank_label.setStyleSheet("font-size: 18px; color: #2B579A; font-weight: bold;")
        result_layout.addWidget(self.rank_label)
        self.batch_label = QLabel('批次线: --')
        self.batch_label.setStyleSheet("font-size: 13px; color: #475569;")
        result_layout.addWidget(self.batch_label)
        self.equiv_label = QLabel('等效分: --')
        self.equiv_label.setStyleSheet("font-size: 13px; color: #475569;")
        result_layout.addWidget(self.equiv_label)
        layout.addWidget(self.result_group)

        # Batch table
        layout.addWidget(QLabel('历年批次线对比'))
        self.batch_table = QTableWidget()
        self.batch_table.setColumnCount(4)
        self.batch_table.setHorizontalHeaderLabels(['年份', '类别', '批次', '分数线'])
        self.batch_table.setMinimumHeight(220)
        self.batch_table.setStyleSheet(
            "QTableWidget { border: 1px solid #e2e8f0; gridline-color: #f1f5f9; }"
            "QHeaderView::section { background: #f8fafc; padding: 6px; border: none; "
            "border-bottom: 2px solid #e2e8f0; font-weight: bold; }"
        )
        layout.addWidget(self.batch_table)
        layout.addStretch()
        self._load_batch_table()

    def _make_inputs(self):
        inputs = []
        for text in ['高考年份:', '选科类别:', '你的分数:']:
            lbl = QLabel(text)
            lbl.setStyleSheet("font-size: 13px; color: #475569;")
            inputs.append(lbl)

            if '年份' in text:
                combo = QComboBox()
                combo.setStyleSheet(INPUT_STYLE)
                combo.addItems(['2024', '2025'])
                combo.setCurrentText('2025')
                self.year_combo = combo
                inputs.append(combo)
            elif '选科' in text:
                combo = QComboBox()
                combo.setStyleSheet(INPUT_STYLE)
                combo.addItems(['物理类', '历史类'])
                self.cat_combo = combo
                inputs.append(combo)
            elif '分数' in text:
                edit = QLineEdit()
                edit.setStyleSheet(INPUT_STYLE)
                edit.setPlaceholderText('输入分数，如 580')
                edit.setFixedWidth(120)
                self.score_input = edit
                inputs.append(edit)

        btn = QPushButton('查询')
        btn.setObjectName('primary')
        btn.setStyleSheet(BTN_STYLE)
        btn.clicked.connect(self._on_query)
        inputs.append(btn)
        return inputs

    def _on_query(self):
        try:
            score = int(self.score_input.text())
        except ValueError:
            QMessageBox.warning(self, '输入错误', '请输入有效的分数')
            return

        year = int(self.year_combo.currentText())
        category = self.cat_combo.currentText()

        rank = score_to_rank(score, year, category)
        if rank is None:
            self.rank_label.setText('位次: 未查到数据。请确认已导入一分一段表数据。')
            return

        self.rank_label.setText(f'位次: 第 {rank:,} 名（{category}）')

        batch_lines = get_batch_lines(year, category)
        if batch_lines:
            batch_text = ' | '.join(f"{b['batch']}: {b['score']}分" for b in batch_lines)
        else:
            batch_text = '暂无批次线数据'
        self.batch_label.setText(f'批次线: {batch_text}')

        equiv = get_equivalent_scores(score, year, [2023, 2024], category)
        parts = [f"以位次 {rank:,} 为基准换算"]
        if '2024_score' in equiv:
            parts.append(f"2024年 ≈ {equiv.get('2024_score', '--')}分")
        if '2023_score' in equiv:
            parts.append(f"2023年 ≈ {equiv.get('2023_score', '--')}分")
        self.equiv_label.setText('等效分: ' + '  |  '.join(parts))

    def _load_batch_table(self):
        conn = get_conn()
        rows = conn.execute(
            "SELECT year, category, batch, score FROM batch_line ORDER BY year DESC, score DESC"
        ).fetchall()
        conn.close()
        self.batch_table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self.batch_table.setItem(i, 0, QTableWidgetItem(str(r['year'])))
            self.batch_table.setItem(i, 1, QTableWidgetItem(r['category']))
            self.batch_table.setItem(i, 2, QTableWidgetItem(r['batch']))
            self.batch_table.setItem(i, 3, QTableWidgetItem(str(r['score'])))
        self.batch_table.resizeColumnsToContents()
