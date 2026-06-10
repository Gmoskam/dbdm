import os
import sqlite3

# --- Пути ---
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "MebelSalone.db")

RESOURCES_DIR = os.path.join(BASE_DIR, "resources")
ICONS_DIR = os.path.join(RESOURCES_DIR, "icon")
PHOTOS_DIR = os.path.join(RESOURCES_DIR, "products")

APP_ICON_ICO = os.path.join(ICONS_DIR, "icon.ico")
APP_ICON_PNG = os.path.join(ICONS_DIR, "icon.png")
APP_LOGO = os.path.join(ICONS_DIR, "icon.png")
PICTURE_PNG = os.path.join(RESOURCES_DIR, "picture.png")

# --- Цвета (по руководству, не менять) ---
COLOR_MAIN_BG = "#FFFFFF"
COLOR_EXTRA_BG = "#F0F8FF"
COLOR_ACCENT = "#0000FF"
COLOR_TEXT = "#000000"
COLOR_TEXT_LIGHT = "#FFFFFF"
COLOR_DISCOUNT_HIGH_BG = "#008080"
COLOR_STOCK_ZERO_BG = "#CCCCCC"
COLOR_BORDER = "#CCCCCC"
GRAY_LIGHT = "#F5F5F5"
GRAY_BORDER = "#DADADA"
GRAY_BUTTON = "#E0E0E0"

FONT_FAMILY = "Calibri"
FONT_SIZE = 10

# Алиасы для совместимости
WHITE = COLOR_MAIN_BG
BLUE = COLOR_ACCENT
BLACK = COLOR_TEXT
FONT = FONT_FAMILY

# --- Скругления и отступы (новый визуальный стиль) ---
RADIUS_SM = 8
RADIUS_MD = 14
RADIUS_LG = 20
RADIUS_PILL = 24


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON")
    conn.row_factory = sqlite3.Row
    return conn


def set_window_icon(widget):
    from PyQt6.QtGui import QIcon
    if os.path.exists(APP_ICON_ICO):
        widget.setWindowIcon(QIcon(APP_ICON_ICO))
    elif os.path.exists(APP_ICON_PNG):
        widget.setWindowIcon(QIcon(APP_ICON_PNG))


def make_circle_pixmap(pixmap, size):
    from PyQt6.QtGui import QPixmap, QPainter, QBrush
    from PyQt6.QtCore import Qt

    if pixmap.isNull():
        return QPixmap()

    src_w, src_h = pixmap.width(), pixmap.height()
    crop_size = min(src_w, src_h)
    crop_x, crop_y = (src_w - crop_size) // 2, (src_h - crop_size) // 2
    cropped = pixmap.copy(crop_x, crop_y, crop_size, crop_size)
    scaled = cropped.scaled(size, size, Qt.AspectRatioMode.KeepAspectRatio,
                            Qt.TransformationMode.SmoothTransformation)

    circle_pixmap = QPixmap(size, size)
    circle_pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(circle_pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    painter.setBrush(QBrush(scaled))
    painter.setPen(Qt.PenStyle.NoPen)
    painter.drawEllipse(0, 0, size, size)
    painter.end()
    return circle_pixmap


def btn_primary_style():
    return f"""
        QPushButton {{
            background-color: {COLOR_ACCENT};
            color: {COLOR_TEXT_LIGHT};
            border: none;
            border-radius: {RADIUS_PILL}px;
            padding: 12px 28px;
            font-weight: bold;
        }}
        QPushButton:hover {{ background-color: #0000cc; }}
        QPushButton:pressed {{ background-color: #000099; }}
    """


def btn_secondary_style():
    return f"""
        QPushButton {{
            background-color: {COLOR_EXTRA_BG};
            color: {COLOR_TEXT};
            border: 2px solid {COLOR_ACCENT};
            border-radius: {RADIUS_PILL}px;
            padding: 12px 28px;
            font-weight: bold;
        }}
        QPushButton:hover {{
            background-color: #e6f2ff;
            border-color: #0000cc;
        }}
        QPushButton:pressed {{ background-color: #cce6ff; }}
    """


def btn_gray_style():
    return f"""
        QPushButton {{
            background-color: {GRAY_BUTTON};
            color: {COLOR_TEXT};
            border: none;
            border-radius: {RADIUS_MD}px;
            padding: 10px 24px;
            font-weight: bold;
        }}
        QPushButton:hover {{ background-color: #CCCCCC; }}
    """


def field_style():
    return f"""
        QLineEdit, QTextEdit, QComboBox, QDateEdit {{
            background-color: {COLOR_MAIN_BG};
            color: {COLOR_TEXT};
            border: 1px solid {GRAY_BORDER};
            border-radius: {RADIUS_SM}px;
            padding: 8px 12px;
            min-height: 30px;
        }}
        QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QDateEdit:focus {{
            border: 2px solid {COLOR_ACCENT};
        }}
    """
