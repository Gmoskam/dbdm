import sys
from database import create_tables, main_import_data
from PyQt6.QtWidgets import QApplication
from PyQt6.QtGui import QFont, QIcon
from config import APP_ICON_ICO, APP_ICON_PNG, FONT_FAMILY
from UI.windows import LoginDialog, ProductsWindow


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    app.setFont(QFont(FONT_FAMILY, 10))

    if __import__('os').path.exists(APP_ICON_ICO):
        app.setWindowIcon(QIcon(APP_ICON_ICO))
    elif __import__('os').path.exists(APP_ICON_PNG):
        app.setWindowIcon(QIcon(APP_ICON_PNG))

    login = LoginDialog()
    if not login.exec():
        sys.exit(0)

    window = ProductsWindow(login.user_data)
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    create_tables()
    main_import_data()
    main()
