import os
from decimal import Decimal

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QFont, QPixmap, QIcon, QAction
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QLabel,
    QLineEdit, QFormLayout, QMessageBox, QWidget, QMainWindow,
    QScrollArea, QComboBox, QFrame, QGridLayout, QMenu
)

from config import (
    APP_LOGO, PHOTOS_DIR, PICTURE_PNG,
    get_connection, set_window_icon, make_circle_pixmap,
    COLOR_MAIN_BG, COLOR_EXTRA_BG, COLOR_ACCENT, COLOR_TEXT,
    COLOR_TEXT_LIGHT, COLOR_DISCOUNT_HIGH_BG, COLOR_STOCK_ZERO_BG,
    COLOR_BORDER, FONT_FAMILY, RADIUS_SM, RADIUS_MD, RADIUS_LG,
    btn_primary_style, btn_secondary_style, field_style,
)


class LoginFormDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.user_data = None
        self.setWindowTitle("Авторизация — МебельОрг")
        self.setFixedSize(420, 520)
        self.setStyleSheet(f"background-color: {COLOR_MAIN_BG};")
        self.setFont(QFont(FONT_FAMILY, 10))
        set_window_icon(self)

        layout = QVBoxLayout(self)
        layout.setSpacing(18)
        layout.setContentsMargins(36, 32, 36, 32)

        logo = QLabel()
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if os.path.exists(APP_LOGO):
            pix = QPixmap(APP_LOGO)
            if not pix.isNull():
                logo.setPixmap(make_circle_pixmap(pix, 80))
        else:
            logo.setText("🏢")
            logo.setFont(QFont(FONT_FAMILY, 40))
            logo.setStyleSheet(f"color: {COLOR_ACCENT};")
        layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Вход в систему")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFont(QFont(FONT_FAMILY, 17, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {COLOR_ACCENT};")
        layout.addWidget(title)

        form = QWidget()
        form.setStyleSheet(f"background-color: {COLOR_EXTRA_BG}; border-radius: {RADIUS_LG}px;")
        form_layout = QVBoxLayout(form)
        form_layout.setSpacing(14)
        form_layout.setContentsMargins(24, 24, 24, 24)

        lbl_style = f"color: {COLOR_TEXT}; font-weight: bold;"
        inp_style = field_style()

        login_lbl = QLabel("Логин")
        login_lbl.setStyleSheet(lbl_style)
        self.login_edit = QLineEdit()
        self.login_edit.setPlaceholderText("email@example.com")
        self.login_edit.setMinimumHeight(40)
        self.login_edit.setStyleSheet(inp_style)

        pass_lbl = QLabel("Пароль")
        pass_lbl.setStyleSheet(lbl_style)
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_edit.setPlaceholderText("••••••••")
        self.password_edit.setMinimumHeight(40)
        self.password_edit.setStyleSheet(inp_style)
        self.password_edit.returnPressed.connect(self.login)

        form_layout.addWidget(login_lbl)
        form_layout.addWidget(self.login_edit)
        form_layout.addWidget(pass_lbl)
        form_layout.addWidget(self.password_edit)
        layout.addWidget(form)

        btn_ok = QPushButton("Войти")
        btn_ok.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_ok.setMinimumHeight(46)
        btn_ok.setStyleSheet(btn_primary_style())
        btn_ok.clicked.connect(self.login)

        btn_cancel = QPushButton("Отмена")
        btn_cancel.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_cancel.setMinimumHeight(46)
        btn_cancel.setStyleSheet(btn_secondary_style())
        btn_cancel.clicked.connect(self.reject)

        layout.addWidget(btn_ok)
        layout.addWidget(btn_cancel)
        self.login_edit.setFocus()

    def login(self):
        login = self.login_edit.text().strip()
        password = self.password_edit.text()
        if not login:
            QMessageBox.warning(self, "Предупреждение", "Введите логин (email).")
            self.login_edit.setFocus()
            return
        if not password:
            QMessageBox.warning(self, "Предупреждение", "Введите пароль.")
            self.password_edit.setFocus()
            return
        try:
            conn = get_connection()
            try:
                cur = conn.cursor()
                cur.execute(
                    "SELECT id, full_name, role_id, password FROM users WHERE login = ?",
                    (login,)
                )
                user = cur.fetchone()
                if not user:
                    QMessageBox.critical(self, "Ошибка", f"Пользователь «{login}» не найден.")
                    return
                if user['password'] != password:
                    QMessageBox.critical(self, "Ошибка", "Неверный пароль.")
                    self.password_edit.clear()
                    self.password_edit.setFocus()
                    return
                cur.execute("SELECT name FROM roles WHERE id = ?", (user['role_id'],))
                role = cur.fetchone()
                self.user_data = {
                    'id': user['id'],
                    'full_name': user['full_name'],
                    'role_name': role['name'] if role else 'Гость'
                }
                self.accept()
            finally:
                conn.close()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось подключиться к базе данных:\n{e}")


class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.user_data = None
        self.setWindowTitle("МебельОрг — Вход")
        self.setFixedSize(440, 520)
        self.setStyleSheet(f"background-color: {COLOR_MAIN_BG};")
        self.setFont(QFont(FONT_FAMILY, 10))
        set_window_icon(self)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(48, 48, 48, 48)
        layout.setSpacing(20)

        logo = QLabel()
        logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if os.path.exists(APP_LOGO):
            pix = QPixmap(APP_LOGO)
            if not pix.isNull():
                logo.setPixmap(make_circle_pixmap(pix, 100))
        else:
            logo.setText("🏢")
            logo.setFont(QFont(FONT_FAMILY, 50))
            logo.setStyleSheet(f"color: {COLOR_ACCENT};")
        layout.addWidget(logo, alignment=Qt.AlignmentFlag.AlignCenter)

        welcome = QLabel("Добро пожаловать!")
        welcome.setAlignment(Qt.AlignmentFlag.AlignCenter)
        welcome.setFont(QFont(FONT_FAMILY, 20, QFont.Weight.Bold))
        welcome.setStyleSheet(f"color: {COLOR_ACCENT};")
        layout.addWidget(welcome)

        subtitle = QLabel("Выберите способ входа")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setFont(QFont(FONT_FAMILY, 12))
        subtitle.setStyleSheet(f"color: {COLOR_TEXT};")
        layout.addWidget(subtitle)

        layout.addSpacing(10)

        btn_login = QPushButton("Войти в аккаунт")
        btn_login.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_login.setMinimumHeight(54)
        btn_login.setStyleSheet(btn_primary_style())
        btn_login.clicked.connect(self.open_login_form)

        btn_guest = QPushButton("Продолжить как гость")
        btn_guest.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_guest.setMinimumHeight(54)
        btn_guest.setStyleSheet(btn_secondary_style())
        btn_guest.clicked.connect(self.guest_click)

        layout.addWidget(btn_login)
        layout.addWidget(btn_guest)
        layout.addStretch()

    def open_login_form(self):
        dlg = LoginFormDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.user_data = dlg.user_data
            self.accept()

    def guest_click(self):
        self.user_data = {'id': None, 'full_name': 'Гость', 'role_name': 'Гость'}
        self.accept()


class ProductsWindow(QMainWindow):
    def __init__(self, user_data):
        super().__init__()
        self.user_data = user_data
        self.products = []
        self.product_editor_opened = False

        self.setWindowTitle("Каталог товаров — МебельОрг")
        self.resize(1180, 820)
        set_window_icon(self)
        self.setFont(QFont(FONT_FAMILY, 10))
        self.setStyleSheet(f"QMainWindow {{ background-color: {COLOR_MAIN_BG}; }}")

        central = QWidget()
        central.setStyleSheet(f"background-color: {COLOR_MAIN_BG};")
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(24, 20, 24, 20)
        root.setSpacing(18)

        # --- Шапка: бренд по центру ---
        brand_row = QHBoxLayout()
        brand_row.addStretch()
        brand_inner = QVBoxLayout()
        brand_inner.setSpacing(4)
        brand_inner.setAlignment(Qt.AlignmentFlag.AlignCenter)

        logo_label = QLabel()
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if os.path.exists(APP_LOGO):
            pix = QPixmap(APP_LOGO)
            if not pix.isNull():
                logo_label.setPixmap(pix.scaled(44, 44, Qt.AspectRatioMode.KeepAspectRatio,
                                                Qt.TransformationMode.SmoothTransformation))
        brand_inner.addWidget(logo_label, alignment=Qt.AlignmentFlag.AlignCenter)

        title = QLabel("ООО «МебельОрг»")
        title.setFont(QFont(FONT_FAMILY, 17, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {COLOR_ACCENT};")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        brand_inner.addWidget(title)
        brand_row.addLayout(brand_inner)
        brand_row.addStretch()
        root.addLayout(brand_row)

        # --- Панель пользователя ---
        toolbar = QHBoxLayout()
        toolbar.setSpacing(12)
        self.user_label = QLabel(user_data['full_name'])
        self.user_label.setFont(QFont(FONT_FAMILY, 11, QFont.Weight.Bold))
        self.user_label.setStyleSheet(f"color: {COLOR_TEXT};")
        self.role_label = QLabel(f"({user_data['role_name']})")
        self.role_label.setStyleSheet("color: #555555;")
        toolbar.addWidget(self.user_label)
        toolbar.addWidget(self.role_label)
        toolbar.addStretch()

        self.btn_orders = QPushButton("Заказы")
        self.btn_orders.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_orders.setFixedHeight(38)
        self.btn_orders.setStyleSheet(btn_secondary_style())
        self.btn_orders.clicked.connect(self.open_orders)

        btn_logout = QPushButton("Выход")
        btn_logout.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_logout.setFixedHeight(38)
        btn_logout.setStyleSheet(btn_primary_style())
        btn_logout.clicked.connect(self.logout)

        toolbar.addWidget(self.btn_orders)
        toolbar.addWidget(btn_logout)
        root.addLayout(toolbar)

        # --- Фильтры (сетка 2×2) ---
        self.filter_wrap = QFrame()
        self.filter_wrap.setStyleSheet(f"""
            QFrame {{
                background-color: {COLOR_EXTRA_BG};
                border-radius: {RADIUS_MD}px;
                border: 1px solid {COLOR_BORDER};
            }}
            QLabel {{ color: {COLOR_TEXT}; font-weight: bold; background: transparent; }}
        """)
        filter_grid = QGridLayout(self.filter_wrap)
        filter_grid.setContentsMargins(16, 14, 16, 14)
        filter_grid.setSpacing(10)

        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("Артикул, название, категория...")
        self.search_edit.setStyleSheet(field_style())

        self.disc_combo = QComboBox()
        self.disc_combo.addItems(["Все диапазоны", "0-10,99%", "11-14,99%", "15% и более"])
        self.disc_combo.setStyleSheet(field_style())

        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["Без сортировки", "Цена ↑", "Цена ↓", "Остаток ↑", "Остаток ↓"])
        self.sort_combo.setStyleSheet(field_style())

        filter_grid.addWidget(QLabel("Поиск"), 0, 0)
        filter_grid.addWidget(self.search_edit, 0, 1)
        filter_grid.addWidget(QLabel("Скидка"), 0, 2)
        filter_grid.addWidget(self.disc_combo, 0, 3)
        filter_grid.addWidget(QLabel("Сортировка"), 1, 0)
        filter_grid.addWidget(self.sort_combo, 1, 1, 1, 3)
        root.addWidget(self.filter_wrap)

        # --- Кнопка администратора ---
        self.admin_wrap = QWidget()
        admin_layout = QHBoxLayout(self.admin_wrap)
        admin_layout.setContentsMargins(0, 0, 0, 0)
        self.btn_add = QPushButton("Добавить товар")
        self.btn_add.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_add.setFixedHeight(42)
        self.btn_add.setStyleSheet(btn_primary_style())
        self.btn_add.clicked.connect(self.add_product)
        admin_layout.addWidget(self.btn_add)
        admin_layout.addStretch()
        root.addWidget(self.admin_wrap)

        # --- Список товаров ---
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        self.products_container = QWidget()
        self.products_layout = QVBoxLayout(self.products_container)
        self.products_layout.setSpacing(14)
        self.products_layout.setContentsMargins(0, 0, 0, 0)
        self.products_layout.addStretch()
        self.scroll_area.setWidget(self.products_container)
        root.addWidget(self.scroll_area)

        self.search_edit.textChanged.connect(self.apply_filters)
        self.disc_combo.currentTextChanged.connect(self.apply_filters)
        self.sort_combo.currentTextChanged.connect(self.apply_filters)
        self.apply_role_rules()
        self.load_products()

    def apply_role_rules(self):
        advanced = self.user_data['role_name'] in ("Менеджер", "Администратор")
        self.filter_wrap.setVisible(advanced)
        self.admin_wrap.setVisible(self.user_data['role_name'] == "Администратор")
        self.btn_orders.setVisible(advanced)

    def load_products(self):
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT p.id, p.article, p.name, p.price, p.discount, p.quantity, p.image_path,
                       p.description, c.name AS category_name, m.name AS manufacturer_name,
                       s.name AS supplier_name, u.name AS unit_name
                FROM products p
                LEFT JOIN categories c ON c.id = p.category_id
                LEFT JOIN manufacturers m ON m.id = p.manufacturer_id
                LEFT JOIN suppliers s ON s.id = p.supplier_id
                LEFT JOIN units u ON u.id = p.unit_id
                ORDER BY p.id
            """)
            self.products = [dict(row) for row in cur.fetchall()]
        finally:
            conn.close()
        self.apply_filters()

    def photo_pixmap(self, photo_file):
        if photo_file and photo_file != "picture.png":
            p = os.path.join(PHOTOS_DIR, photo_file)
            if os.path.exists(p):
                pix = QPixmap(p)
                if not pix.isNull():
                    return pix.scaled(180, 130, Qt.AspectRatioMode.KeepAspectRatio,
                                      Qt.TransformationMode.SmoothTransformation)
        if os.path.exists(PICTURE_PNG):
            return QPixmap(PICTURE_PNG).scaled(180, 130, Qt.AspectRatioMode.KeepAspectRatio,
                                                  Qt.TransformationMode.SmoothTransformation)
        return QPixmap()

    def apply_filters(self):
        data = list(self.products)
        if self.user_data['role_name'] in ("Менеджер", "Администратор"):
            text = self.search_edit.text().strip().lower()
            disc = self.disc_combo.currentText()
            sort = self.sort_combo.currentText()
            if text:
                data = [x for x in data if any(
                    text in str(f or '').lower()
                    for f in [x.get('name'), x.get('article'),
                              x.get('category_name'), x.get('supplier_name')]
                )]
            if disc == "0-10,99%":
                data = [x for x in data if float(x.get('discount', 0)) < 11]
            elif disc == "11-14,99%":
                data = [x for x in data if 11 <= float(x.get('discount', 0)) < 15]
            elif disc == "15% и более":
                data = [x for x in data if float(x.get('discount', 0)) >= 15]
            if sort == "Цена ↑":
                data.sort(key=lambda r: float(r.get('price', 0)), reverse=True)
            elif sort == "Цена ↓":
                data.sort(key=lambda r: float(r.get('price', 0)))
            elif sort == "Остаток ↑":
                data.sort(key=lambda r: int(r.get('quantity', 0)), reverse=True)
            elif sort == "Остаток ↓":
                data.sort(key=lambda r: int(r.get('quantity', 0)))
        self.display_products(data)

    def display_products(self, products):
        while self.products_layout.count() > 1:
            item = self.products_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        for idx, prod in enumerate(products):
            self.products_layout.insertWidget(idx, self.create_product_card(prod))

    def create_product_card(self, prod):
        card = QFrame()
        card.setObjectName("productCard")
        card.setMinimumHeight(200)
        card.setCursor(Qt.CursorShape.PointingHandCursor)

        discount = float(prod.get('discount', 0))
        stock = int(prod.get('quantity', 0))
        base = f"""
            QFrame#productCard {{
                background-color: {COLOR_MAIN_BG};
                border: 1px solid {COLOR_BORDER};
                border-radius: {RADIUS_MD}px;
            }}
            QFrame#productCard:hover {{ border: 2px solid {COLOR_ACCENT}; }}
            QWidget {{ background-color: transparent; }}
        """
        if discount > 15:
            card.setStyleSheet(base + f"QFrame#productCard {{ background-color: {COLOR_DISCOUNT_HIGH_BG}; }}")
            is_high = True
        elif stock == 0:
            card.setStyleSheet(base + f"QFrame#productCard {{ background-color: {COLOR_STOCK_ZERO_BG}; }}")
            is_high = False
        else:
            card.setStyleSheet(base)
            is_high = False

        text_color = COLOR_TEXT_LIGHT if is_high else COLOR_TEXT
        accent_color = COLOR_TEXT_LIGHT if is_high else COLOR_ACCENT
        muted_color = COLOR_TEXT_LIGHT if is_high else "#555555"

        outer = QHBoxLayout(card)
        outer.setSpacing(16)
        outer.setContentsMargins(16, 14, 16, 14)

        # Фото слева
        photo_label = QLabel()
        photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        pix = self.photo_pixmap(prod.get("image_path"))
        photo_label.setPixmap(pix if not pix.isNull() else QPixmap())
        photo_label.setFixedSize(150, 110)
        photo_label.setStyleSheet(f"border-radius: {RADIUS_SM}px; background: {COLOR_EXTRA_BG};")
        outer.addWidget(photo_label)

        # Центральный блок
        center = QVBoxLayout()
        center.setSpacing(6)

        name_label = QLabel(prod.get("name") or "Без названия")
        name_label.setFont(QFont(FONT_FAMILY, 13, QFont.Weight.Bold))
        name_label.setStyleSheet(f"color: {text_color};")
        center.addWidget(name_label)

        cat_label = QLabel(prod.get("category_name") or "Без категории")
        cat_label.setFont(QFont(FONT_FAMILY, 10))
        cat_label.setStyleSheet(f"color: {accent_color};")
        center.addWidget(cat_label)

        desc_label = QLabel(prod.get("description") or "Описание отсутствует")
        desc_label.setWordWrap(True)
        desc_label.setFont(QFont(FONT_FAMILY, 9))
        desc_label.setStyleSheet(f"color: {muted_color};")
        center.addWidget(desc_label)

        info_grid = QGridLayout()
        info_grid.setSpacing(4)
        for col, (lbl, val) in enumerate([
            ("Производитель", prod.get('manufacturer_name') or '—'),
            ("Поставщик", prod.get('supplier_name') or '—'),
        ]):
            l = QLabel(f"{lbl}: {val}")
            l.setFont(QFont(FONT_FAMILY, 9))
            l.setStyleSheet(f"color: {text_color};")
            info_grid.addWidget(l, 0, col)

        price = Decimal(str(prod.get("price") or 0))
        final_price = (price * (Decimal("100") - Decimal(str(discount))) / Decimal("100")).quantize(Decimal("0.01"))
        unit = prod.get("unit_name") or "шт."

        price_row = QHBoxLayout()
        if discount > 0:
            old_p = QLabel(f"{price:.2f} ₽")
            old_p.setStyleSheet("color: #FF0000; text-decoration: line-through;")
            new_p = QLabel(f"{final_price:.2f} ₽")
            new_p.setFont(QFont(FONT_FAMILY, 11, QFont.Weight.Bold))
            new_p.setStyleSheet(f"color: {text_color};")
            price_row.addWidget(old_p)
            price_row.addWidget(new_p)
        else:
            cur_p = QLabel(f"{price:.2f} ₽")
            cur_p.setFont(QFont(FONT_FAMILY, 11, QFont.Weight.Bold))
            cur_p.setStyleSheet(f"color: {text_color};")
            price_row.addWidget(cur_p)
        price_row.addStretch()
        center.addLayout(info_grid)
        center.addLayout(price_row)

        stock_lbl = QLabel(f"Остаток: {stock} {unit}")
        stock_lbl.setFont(QFont(FONT_FAMILY, 9))
        stock_lbl.setStyleSheet(f"color: {muted_color};")
        center.addWidget(stock_lbl)
        center.addStretch()
        outer.addLayout(center, stretch=3)

        # Скидка справа — вертикальный бейдж
        badge = QFrame()
        badge.setFixedWidth(110)
        badge.setStyleSheet(f"""
            QFrame {{
                background-color: {COLOR_EXTRA_BG if not is_high else 'rgba(255,255,255,0.15)'};
                border-radius: {RADIUS_MD}px;
                border: 1px solid {accent_color};
            }}
        """)
        badge_layout = QVBoxLayout(badge)
        badge_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        badge_layout.setSpacing(4)

        if discount > 0:
            disc_val = QLabel(f"{discount:.0f}%")
            disc_val.setFont(QFont(FONT_FAMILY, 20, QFont.Weight.Bold))
            disc_val.setAlignment(Qt.AlignmentFlag.AlignCenter)
            disc_val.setStyleSheet(f"color: {text_color if is_high else '#FF6600'};")
            badge_layout.addWidget(disc_val)
            saved = QLabel(f"−{(price - final_price):.0f} ₽")
            saved.setAlignment(Qt.AlignmentFlag.AlignCenter)
            saved.setStyleSheet(f"color: {text_color}; font-size: 9pt;")
            badge_layout.addWidget(saved)
        else:
            no_d = QLabel("—")
            no_d.setAlignment(Qt.AlignmentFlag.AlignCenter)
            no_d.setStyleSheet(f"color: {muted_color};")
            badge_layout.addWidget(no_d)

        outer.addWidget(badge)
        card.product_id = prod["id"]

        def mouse_press_handler(event):
            if self.user_data['role_name'] == "Администратор" and event.button() == Qt.MouseButton.RightButton:
                menu = QMenu()
                edit_action = QAction("Редактировать", menu)
                delete_action = QAction("Удалить", menu)
                menu.addAction(edit_action)
                menu.addAction(delete_action)
                action = menu.exec(card.mapToGlobal(event.pos()))
                if action == edit_action:
                    self.edit_product_by_id(prod["id"])
                elif action == delete_action:
                    self.delete_product_by_id(prod["id"])
            event.ignore()

        card.mousePressEvent = mouse_press_handler
        card.mouseDoubleClickEvent = lambda e, pid=prod["id"]: (
            self.edit_product_by_id(pid) if self.user_data['role_name'] == "Администратор" else None
        )
        return card

    def edit_product_by_id(self, product_id):
        if self.product_editor_opened:
            QMessageBox.warning(self, "Внимание", "Окно редактирования уже открыто.")
            return
        self.product_editor_opened = True
        from UI.dialogs import ProductFormDialog
        ok = ProductFormDialog(product_id).exec()
        self.product_editor_opened = False
        if ok:
            self.load_products()

    def delete_product_by_id(self, product_id):
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT COUNT(*) FROM order_items WHERE product_id=?", (product_id,))
            if cur.fetchone()[0] > 0:
                QMessageBox.warning(self, "Невозможно удалить", "Товар присутствует в заказах.")
                return
            if QMessageBox.question(self, "Подтверждение", "Удалить товар?") == QMessageBox.StandardButton.Yes:
                cur.execute("DELETE FROM products WHERE id=?", (product_id,))
                conn.commit()
                self.load_products()
        finally:
            conn.close()

    def add_product(self):
        if self.user_data['role_name'] != "Администратор":
            return
        if self.product_editor_opened:
            QMessageBox.warning(self, "Внимание", "Окно редактирования уже открыто.")
            return
        self.product_editor_opened = True
        from UI.dialogs import ProductFormDialog
        ok = ProductFormDialog(None).exec()
        self.product_editor_opened = False
        if ok:
            self.load_products()

    def open_orders(self):
        from UI.dialogs import OrdersDialog
        OrdersDialog(self.user_data, self).exec()

    def logout(self):
        self.close()
        dlg = LoginDialog()
        if dlg.exec():
            self.next_window = ProductsWindow(dlg.user_data)
            self.next_window.show()