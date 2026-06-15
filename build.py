"""Build the application into a single .exe using PyInstaller."""
import subprocess
import sys
import os


def build():
    app_dir = os.path.dirname(os.path.abspath(__file__))
    sep = ';' if sys.platform == 'win32' else ':'

    cmd = [
        sys.executable, '-m', 'PyInstaller',
        '--onefile',
        '--windowed',
        '--name', '河南高考志愿助手',
        '--add-data', f'{os.path.join(app_dir, "data")}{sep}data',
        '--add-data', f'{os.path.join(app_dir, "app")}{sep}app',
        '--hidden-import', 'openpyxl',
        '--clean',
        '--noconfirm',
        os.path.join(app_dir, 'main.py'),
    ]

    subprocess.run(cmd, check=True)
    print("\nBuild complete! Output: dist/河南高考志愿助手.exe")


if __name__ == '__main__':
    build()
