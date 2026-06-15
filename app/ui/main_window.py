"""Main window with custom sidebar navigation."""
from PySide6.QtWidgets import (QMainWindow, QStackedWidget, QVBoxLayout,
                                QWidget, QHBoxLayout, QListWidget,
                                QListWidgetItem, QLabel, QFrame)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QFont, QIcon
from app.ui.pages.score_query import ScoreQueryPage
from app.ui.pages.recommend import RecommendPage
from app.ui.pages.advisor import AdvisorPage
from app.ui.pages.school_browse import SchoolBrowsePage
from app.ui.pages.export_page import ExportPage


NAV_STYLE = """
QListWidget {
    background-color: #1e293b;
    border: none;
    padding: 8px 4px;
    color: #cbd5e1;
    font-size: 14px;
}
QListWidget::item {
    padding: 12px 16px;
    border-radius: 8px;
    margin: 2px 8px;
}
QListWidget::item:selected {
    background-color: #2B579A;
    color: white;
    font-weight: bold;
}
QListWidget::item:hover:!selected {
    background-color: #334155;
    color: #f1f5f9;
}
"""


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('河南高考志愿助手')
        self.resize(1200, 780)
        self.setStyleSheet("QMainWindow { background-color: #f8fafc; }")

        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setFixedWidth(200)
        sidebar.setStyleSheet("QFrame { background-color: #1e293b; }")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 16, 0, 16)
        sidebar_layout.setSpacing(0)

        title = QLabel('  🎓 高考志愿助手')
        title.setStyleSheet("color: white; font-size: 16px; font-weight: bold; padding: 8px 16px;")
        sidebar_layout.addWidget(title)

        self.nav_list = QListWidget()
        self.nav_list.setStyleSheet(NAV_STYLE)
        self.nav_list.setIconSize(QSize(20, 20))

        items = [
            ('📊  分数线查询', 'score'),
            ('🎯  志愿推荐', 'recommend'),
            ('🤖  AI 咨询', 'advisor'),
            ('🏫  院校浏览', 'schools'),
            ('📋  志愿导出', 'export'),
        ]
        for text, key in items:
            item = QListWidgetItem(text)
            item.setData(Qt.UserRole, key)
            item.setSizeHint(QSize(0, 44))
            self.nav_list.addItem(item)

        sidebar_layout.addWidget(self.nav_list)
        sidebar_layout.addStretch()

        version = QLabel('  v1.0 | 河南专版')
        version.setStyleSheet("color: #64748b; font-size: 11px; padding: 8px 16px;")
        sidebar_layout.addWidget(version)
        layout.addWidget(sidebar)

        # Content area
        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(24, 16, 24, 16)

        self.stack = QStackedWidget()
        right_layout.addWidget(self.stack)
        layout.addWidget(right_widget)

        self.score_page = ScoreQueryPage()
        self.recommend_page = RecommendPage()
        self.advisor_page = AdvisorPage()
        self.school_page = SchoolBrowsePage()
        self.export_page = ExportPage()

        self.stack.addWidget(self.score_page)
        self.stack.addWidget(self.recommend_page)
        self.stack.addWidget(self.advisor_page)
        self.stack.addWidget(self.school_page)
        self.stack.addWidget(self.export_page)

        self.nav_list.currentRowChanged.connect(self._on_nav_changed)

        self.recommend_page.export_requested.connect(self._on_export_requested)

        self.stack.setCurrentWidget(self.score_page)
        self.nav_list.setCurrentRow(0)

    def _on_nav_changed(self, index):
        pages = [self.score_page, self.recommend_page, self.advisor_page,
                 self.school_page, self.export_page]
        if 0 <= index < len(pages):
            self.stack.setCurrentWidget(pages[index])

    def _on_export_requested(self, recs, profile):
        self.export_page.set_recommendations(recs, profile)
        self.stack.setCurrentWidget(self.export_page)
        self.nav_list.setCurrentRow(4)
