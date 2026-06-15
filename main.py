"""河南高考志愿助手 — Application Entry Point."""
import sys
import os
import shutil

if getattr(sys, 'frozen', False):
    APP_DIR = os.path.dirname(sys.executable)
    RESOURCE_DIR = sys._MEIPASS
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))
    RESOURCE_DIR = APP_DIR
os.chdir(APP_DIR)

# Copy bundled database to writable location, always overwrite with latest
DB_DIR = os.path.join(APP_DIR, 'data')
os.makedirs(DB_DIR, exist_ok=True)
DB_PATH = os.path.join(DB_DIR, 'schools.db')
BUNDLED_DB = os.path.join(RESOURCE_DIR, 'data', 'schools.db')
if os.path.exists(BUNDLED_DB):
    # Always copy, ensuring data is up-to-date with this build
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    shutil.copy2(BUNDLED_DB, DB_PATH)

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from app.ui.main_window import MainWindow
from app.data.loader import ensure_seed_data
from app.data.database import init_db


def main():
    init_db()
    ensure_seed_data()

    app = QApplication(sys.argv)
    app.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    app.setAttribute(Qt.AA_UseHighDpiPixmaps, True)

    font = QFont("Microsoft YaHei", 10)
    app.setFont(font)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()
