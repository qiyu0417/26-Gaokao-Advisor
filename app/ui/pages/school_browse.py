"""School and major browsing page."""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                                QTableWidgetItem, QHeaderView, QLabel,
                                QComboBox, QLineEdit, QPushButton,
                                QTableWidget, QFrame)
from app.data.database import get_conn


CARD_STYLE = """
QFrame#card {
    background: white;
    border: 1px solid #e2e8f0;
    border-radius: 12px;
    padding: 12px;
}
"""

BTN_STYLE = """
QPushButton#primary {
    background-color: #2B579A; color: white; border: none;
    border-radius: 6px; padding: 8px 20px; font-size: 13px; font-weight: bold;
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


class SchoolBrowsePage(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        title = QLabel('🏫 院校 / 专业浏览')
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #1e293b;")
        layout.addWidget(title)

        card = QFrame()
        card.setObjectName('card')
        card.setStyleSheet(CARD_STYLE)
        filter_layout = QHBoxLayout(card)

        filter_layout.addWidget(QLabel('院校层次:'))
        self.level_combo = QComboBox()
        self.level_combo.setStyleSheet(INPUT_STYLE)
        self.level_combo.addItems(['全部', '985', '211', '双一流', '普通'])
        filter_layout.addWidget(self.level_combo)

        filter_layout.addWidget(QLabel('科类:'))
        self.cat_combo = QComboBox()
        self.cat_combo.setStyleSheet(INPUT_STYLE)
        self.cat_combo.addItems(['物理类/理科', '历史类/文科'])
        filter_layout.addWidget(self.cat_combo)

        filter_layout.addWidget(QLabel('搜索:'))
        self.search_input = QLineEdit()
        self.search_input.setStyleSheet(INPUT_STYLE)
        self.search_input.setPlaceholderText('院校名称或专业关键词')
        filter_layout.addWidget(self.search_input)

        self.search_btn = QPushButton('搜索')
        self.search_btn.setObjectName('primary')
        self.search_btn.setStyleSheet(BTN_STYLE)
        self.search_btn.clicked.connect(self._on_search)
        filter_layout.addWidget(self.search_btn)
        filter_layout.addStretch()
        layout.addWidget(card)

        self.school_table = QTableWidget()
        self.school_table.setColumnCount(7)
        self.school_table.setHorizontalHeaderLabels(
            ['院校名称', '所在地', '层次', '类型', '科类', '去年最低分', '去年最低位次'])
        self.school_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.school_table.setStyleSheet(TABLE_STYLE)
        layout.addWidget(self.school_table)

        layout.addWidget(QLabel('专业学历绑定指数参考'))
        self.major_table = QTableWidget()
        self.major_table.setColumnCount(6)
        self.major_table.setHorizontalHeaderLabels(
            ['专业名称', '学科门类', '学历绑定指数', '说明', 'AI替代风险', '起薪中位数'])
        self.major_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.major_table.setStyleSheet(TABLE_STYLE)
        layout.addWidget(self.major_table)

        self._load_majors()

    def _on_search(self):
        level = self.level_combo.currentText()
        keyword = self.search_input.text().strip()
        cat_choice = self.cat_combo.currentText()

        conn = get_conn()
        query = """
            SELECT s.name, s.city, s.level, s.school_type,
                   sa.category, sa.min_score, sa.min_rank
            FROM school s
            LEFT JOIN school_admission sa ON s.id = sa.school_id AND sa.year = 2025
            WHERE 1=1
        """
        params = []
        if level != '全部':
            query += " AND s.level = ?"
            params.append(level)
        if keyword:
            query += " AND (s.name LIKE ? OR s.city LIKE ?)"
            params.extend([f'%{keyword}%', f'%{keyword}%'])

        # Filter by category
        if '物理' in cat_choice:
            query += " AND (sa.category = '理科' OR sa.category = '物理类' OR sa.category IS NULL)"
        else:
            query += " AND (sa.category = '文科' OR sa.category = '历史类' OR sa.category IS NULL)"

        query += " ORDER BY s.level = '985' DESC, s.level = '211' DESC, s.level = '双一流' DESC, sa.min_score DESC"
        query += " LIMIT 200"

        rows = conn.execute(query, params).fetchall()
        conn.close()

        self.school_table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            cat = r['category'] or '--'
            score = str(r['min_score']) if r['min_score'] else '--'
            rank = f"{r['min_rank']:,}" if r['min_rank'] else '--'
            self.school_table.setItem(i, 0, QTableWidgetItem(r['name']))
            self.school_table.setItem(i, 1, QTableWidgetItem(r['city']))
            self.school_table.setItem(i, 2, QTableWidgetItem(r['level']))
            self.school_table.setItem(i, 3, QTableWidgetItem(r['school_type']))
            self.school_table.setItem(i, 4, QTableWidgetItem(cat))
            self.school_table.setItem(i, 5, QTableWidgetItem(score))
            self.school_table.setItem(i, 6, QTableWidgetItem(rank))

    def _load_majors(self):
        conn = get_conn()
        rows = conn.execute(
            "SELECT name, category, degree_binding, degree_binding_note, ai_replace_risk, avg_salary FROM major ORDER BY degree_binding DESC"
        ).fetchall()
        conn.close()
        self.major_table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self.major_table.setItem(i, 0, QTableWidgetItem(r['name']))
            self.major_table.setItem(i, 1, QTableWidgetItem(r['category']))
            self.major_table.setItem(i, 2, QTableWidgetItem(f"{r['degree_binding']}分"))
            self.major_table.setItem(i, 3, QTableWidgetItem(r['degree_binding_note']))
            risk_map = {1: '极低', 2: '极低', 3: '低', 4: '低', 5: '中', 6: '中', 7: '高', 8: '高', 9: '极高', 10: '极高'}
            self.major_table.setItem(i, 4, QTableWidgetItem(risk_map.get(r['ai_replace_risk'], '中')))
            salary_text = f"¥{r['avg_salary']:,}/年" if r['avg_salary'] else '--'
            self.major_table.setItem(i, 5, QTableWidgetItem(salary_text))
