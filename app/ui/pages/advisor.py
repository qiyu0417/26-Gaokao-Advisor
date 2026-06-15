"""Zhang Xuefeng AI advisor chat page."""
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout,
                                QTextEdit, QPushButton, QLabel,
                                QComboBox, QLineEdit, QFrame, QMessageBox)
from PySide6.QtCore import QTimer
from app.data.models import StudentProfile
from app.services.score_service import score_to_rank
from app.services.advisor_engine import AdvisorEngine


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
QPushButton#closeBtn {
    background-color: #ef4444; color: white; border: none;
    border-radius: 6px; padding: 8px 16px; font-size: 13px;
}
QPushButton#closeBtn:hover { background-color: #dc2626; }
"""

INPUT_STYLE = """
QLineEdit, QComboBox {
    border: 1px solid #cbd5e1; border-radius: 6px;
    padding: 6px 10px; font-size: 13px; background: white;
}
QComboBox::drop-down { border: none; padding-right: 8px; }
"""


class AdvisorPage(QWidget):
    def __init__(self):
        super().__init__()
        self._engine = AdvisorEngine()
        self._state = None

        layout = QVBoxLayout(self)
        layout.setSpacing(12)

        title = QLabel('🤖 张雪峰式 AI 咨询')
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #1e293b;")
        layout.addWidget(title)

        # Setup card
        self.setup_card = QFrame()
        self.setup_card.setObjectName('card')
        self.setup_card.setStyleSheet(CARD_STYLE)
        setup_layout = QVBoxLayout(self.setup_card)

        setup_layout.addWidget(QLabel('请先输入你的基本信息，然后开始咨询'))

        row1 = QHBoxLayout()
        self._add_labeled(row1, '分数:', self._make_lineedit('如 580'))
        self.score_input = row1.itemAt(1).widget()
        self._add_labeled(row1, '选科:', self._make_combo(['物理类', '历史类']))
        self.cat_combo = row1.itemAt(3).widget()
        self._add_labeled(row1, '家庭条件:', self._make_combo(['中等', '较低', '富裕']))
        self.income_combo = row1.itemAt(5).widget()
        setup_layout.addLayout(row1)

        row2 = QHBoxLayout()
        self._add_labeled(row2, '意向城市:', self._make_lineedit('如 郑州,北京'))
        self.city_input = row2.itemAt(1).widget()
        self._add_labeled(row2, '意向专业:', self._make_lineedit('如 计算机'))
        self.major_input = row2.itemAt(3).widget()

        start_btn = QPushButton('开始咨询')
        start_btn.setObjectName('primary')
        start_btn.setStyleSheet(BTN_STYLE)
        start_btn.clicked.connect(self._start)
        row2.addWidget(start_btn)
        setup_layout.addLayout(row2)
        layout.addWidget(self.setup_card)

        # Chat card
        chat_card = QFrame()
        chat_card.setObjectName('card')
        chat_card.setStyleSheet(CARD_STYLE)
        chat_layout = QVBoxLayout(chat_card)

        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setMinimumHeight(350)
        self.chat_display.setStyleSheet("QTextEdit { font-size: 14px; line-height: 1.6; border: 1px solid #e2e8f0; border-radius: 8px; }")
        chat_layout.addWidget(self.chat_display)

        input_row = QHBoxLayout()
        self.msg_input = QLineEdit()
        self.msg_input.setStyleSheet(INPUT_STYLE)
        self.msg_input.setPlaceholderText('输入你的问题...')
        self.msg_input.returnPressed.connect(self._send_message)
        input_row.addWidget(self.msg_input)

        send_btn = QPushButton('发送')
        send_btn.setObjectName('primary')
        send_btn.setStyleSheet(BTN_STYLE)
        send_btn.clicked.connect(self._send_message)
        input_row.addWidget(send_btn)

        close_btn = QPushButton('结束咨询')
        close_btn.setObjectName('closeBtn')
        close_btn.setStyleSheet(BTN_STYLE.replace('closeBtn', 'closeBtn'))
        close_btn.clicked.connect(self._close_dialogue)
        input_row.addWidget(close_btn)
        chat_layout.addLayout(input_row)
        layout.addWidget(chat_card)

    def _make_lineedit(self, placeholder):
        w = QLineEdit()
        w.setStyleSheet(INPUT_STYLE)
        w.setPlaceholderText(placeholder)
        return w

    def _make_combo(self, items):
        w = QComboBox()
        w.setStyleSheet(INPUT_STYLE)
        w.addItems(items)
        return w

    def _add_labeled(self, layout, text, widget):
        lbl = QLabel(text)
        lbl.setStyleSheet("font-size: 13px; color: #475569;")
        layout.addWidget(lbl)
        layout.addWidget(widget)

    def _start(self):
        try:
            score = int(self.score_input.text())
        except ValueError:
            QMessageBox.warning(self, '输入错误', '请输入有效分数')
            return

        category = self.cat_combo.currentText()
        rank = score_to_rank(score, 2025, category)
        if rank is None:
            rank = score * 1000

        preferred_cities = tuple(c.strip() for c in self.city_input.text().split(',') if c.strip())
        preferred_majors = tuple(m.strip() for m in self.major_input.text().split(',') if m.strip())

        profile = StudentProfile(
            score=score, rank=rank, category=category,
            family_income=self.income_combo.currentText(),
            preferred_cities=preferred_cities,
            preferred_majors=preferred_majors,
        )

        self._state = self._engine.start_dialogue(profile)
        self.chat_display.clear()
        content = self._state.history[-1]['content']
        self.chat_display.append(f"🤖 张雪峰: {content}")
        self.setup_card.setVisible(False)

    def _send_message(self):
        if self._state is None:
            QMessageBox.information(self, '提示', '请先点击"开始咨询"')
            return
        msg = self.msg_input.text().strip()
        if not msg:
            return
        self.chat_display.append(f"\n👤 你: {msg}")
        self.msg_input.clear()
        QTimer.singleShot(300, lambda: self._process(msg))

    def _process(self, msg: str):
        if self._state is None:
            return
        resp = self._engine.respond(self._state, msg)
        self.chat_display.append(f"\n🤖 张雪峰: {resp}")
        bar = self.chat_display.verticalScrollBar()
        bar.setValue(bar.maximum())

    def _close_dialogue(self):
        if self._state is None:
            return
        closing = self._engine.close_dialogue(self._state)
        self.chat_display.append(f"\n🤖 张雪峰: {closing}")
        self._state = None
        self.setup_card.setVisible(True)
