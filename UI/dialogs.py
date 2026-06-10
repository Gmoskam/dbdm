import os
import uuid

from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QPixmap, QIcon, QPalette
from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QMessageBox, QComboBox, QLineEdit, QDateEdit,
    QScrollArea, QFrame, QWidget, QGridLayout, QFileDialog, QTextEdit
)
from PIL import Image

from config import (
    PHOTOS_DIR, PICTURE_PNG, get_connection, set_window_icon,
    COLOR_MAIN_BG, COLOR_EXTRA_BG, COLOR_ACCENT, COLOR_TEXT,
    FONT_FAMILY, FONT_SIZE, RADIUS_MD, RADIUS_LG,
    btn_primary_style, btn_secondary_style, btn_gray_style, field_style,
)


class ProductFormDialog(QDialog):
    def __init__(self, product_id):
        super().__init__()
        self.product_id = product_id
        self.old_photo_file = ""
        self.selected_photo_path = ""

        window_title = "Добавление товара" if not product_id else "Редактирование товара"
        self.setWindowTitle(window_title)
        self.setMinimumWidth(680)
        self.setMinimumHeight(560)
        self.setStyleSheet(f"background-color: {COLOR_MAIN_BG};")
        self.setFont(QFont(FONT_FAMILY, FONT_SIZE))
        set_window_icon(self)

        root = QVBoxLayout(self)
        root.setSpacing(16)
        root.setContentsMargins(28, 24, 28, 24)

        title_label = QLabel(window_title)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setFont(QFont(FONT_FAMILY, 15, QFont.Weight.Bold))
        title_label.setStyleSheet(f"color: {COLOR_ACCENT};")
        root.addWidget(title_label)

        body = QHBoxLayout()
        body.setSpacing(20)

        # Левая колонка — поля
        fields_widget = QWidget()
        grid = QGridLayout(fields_widget)
        grid.setSpacing(10)
        label_style = f"color: {COLOR_TEXT}; font-weight: bold;"
        inp_style = field_style()

        def add_field(row, label_text, widget):
            lbl = QLabel(label_text)
            lbl.setStyleSheet(label_style)
            grid.addWidget(lbl, row, 0)
            grid.addWidget(widget, row, 1)

        self.id_edit = QLineEdit()
        self.id_edit.setReadOnly(True)
        self.id_edit.setStyleSheet(f"background-color: #E0E0E0; {inp_style}")

        self.article_edit = QLineEdit()
        self.article_edit.setPlaceholderText("Например: А112Т4")
        self.article_edit.setStyleSheet(inp_style)

        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("Полное наименование")
        self.name_edit.setStyleSheet(inp_style)

        combo_style = inp_style
        self.category_combo = QComboBox()
        self.category_combo.setStyleSheet(combo_style)
        self.manufacturer_combo = QComboBox()
        self.manufacturer_combo.setStyleSheet(combo_style)
        self.supplier_combo = QComboBox()
        self.supplier_combo.setStyleSheet(combo_style)
        self.unit_combo = QComboBox()
        self.unit_combo.setStyleSheet(combo_style)

        self.price_edit = QLineEdit()
        self.price_edit.setPlaceholderText("0.00")
        self.price_edit.setStyleSheet(inp_style)
        self.stock_edit = QLineEdit()
        self.stock_edit.setPlaceholderText("0")
        self.stock_edit.setStyleSheet(inp_style)
        self.discount_edit = QLineEdit()
        self.discount_edit.setPlaceholderText("0")
        self.discount_edit.setStyleSheet(inp_style)

        self.desc_edit = QTextEdit()
        self.desc_edit.setMaximumHeight(72)
        self.desc_edit.setPlaceholderText("Краткое описание...")
        self.desc_edit.setStyleSheet(inp_style)

        self.id_label = QLabel("ID:")
        self.id_label.setStyleSheet(label_style)
        grid.addWidget(self.id_label, 0, 0)
        grid.addWidget(self.id_edit, 0, 1)
        add_field(1, "Артикул:", self.article_edit)
        add_field(2, "Наименование:", self.name_edit)
        add_field(3, "Категория:", self.category_combo)
        add_field(4, "Производитель:", self.manufacturer_combo)
        add_field(5, "Поставщик:", self.supplier_combo)
        add_field(6, "Ед. изм.:", self.unit_combo)
        add_field(7, "Цена (₽):", self.price_edit)
        add_field(8, "Остаток:", self.stock_edit)
        add_field(9, "Скидка (%):", self.discount_edit)
        desc_lbl = QLabel("Описание:")
        desc_lbl.setStyleSheet(label_style)
        grid.addWidget(desc_lbl, 10, 0, Qt.AlignmentFlag.AlignTop)
        grid.addWidget(self.desc_edit, 10, 1)
        body.addWidget(fields_widget, stretch=2)

        # Правая колонка — фото
        photo_frame = QFrame()
        photo_frame.setStyleSheet(
            f"background-color: {COLOR_EXTRA_BG}; border-radius: {RADIUS_MD}px; border: 1px solid #CCCCCC;"
        )
        photo_layout = QVBoxLayout(photo_frame)
        photo_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        photo_layout.setSpacing(12)
        photo_layout.setContentsMargins(16, 16, 16, 16)

        self.photo_label = QLabel()
        self.photo_label.setFixedSize(200, 150)
        self.photo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.photo_label.setStyleSheet(f"background: white; border-radius: {RADIUS_MD}px; border: 1px dashed #999;")
        photo_layout.addWidget(self.photo_label)

        btn_photo = QPushButton("Выбрать фото")
        btn_photo.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_photo.setStyleSheet(btn_secondary_style())
        btn_photo.clicked.connect(self.choose_photo)
        photo_layout.addWidget(btn_photo)
        body.addWidget(photo_frame)
        root.addLayout(body)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_save = QPushButton("Сохранить")
        btn_save.setMinimumHeight(42)
        btn_save.setStyleSheet(btn_primary_style())
        btn_save.clicked.connect(self.save_click)
        btn_back = QPushButton("Назад")
        btn_back.setMinimumHeight(42)
        btn_back.setStyleSheet(btn_gray_style())
        btn_back.clicked.connect(self.reject)
        btn_row.addWidget(btn_save)
        btn_row.addWidget(btn_back)
        root.addLayout(btn_row)

        self.load_lookups()
        if self.product_id:
            self.load_product()
        else:
            self.id_label.hide()
            self.id_edit.hide()
            self.set_preview(PICTURE_PNG)

    def load_lookups(self):
        conn = get_connection()
        try:
            cur = conn.cursor()
            for combo, table in [
                (self.category_combo, "categories"),
                (self.manufacturer_combo, "manufacturers"),
                (self.supplier_combo, "suppliers"),
                (self.unit_combo, "units"),
            ]:
                cur.execute(f"SELECT id, name FROM {table} ORDER BY name")
                for row in cur.fetchall():
                    combo.addItem(row['name'], row['id'])
        finally:
            conn.close()

    def load_product(self):
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT p.id, p.article, p.name, p.price, p.quantity, p.discount,
                       p.image_path, p.description, p.category_id, p.manufacturer_id,
                       p.supplier_id, p.unit_id
                FROM products p WHERE p.id = ?
            """, (self.product_id,))
            row = cur.fetchone()
            if row is None:
                QMessageBox.critical(self, "Ошибка", f"Товар с ID {self.product_id} не найден.")
                self.reject()
                return
            d = dict(row)
            self.id_edit.setText(str(d["id"]))
            self.article_edit.setText(d["article"] or "")
            self.name_edit.setText(d["name"] or "")
            self.price_edit.setText(str(d["price"]))
            self.stock_edit.setText(str(d["quantity"]))
            self.discount_edit.setText(str(d["discount"]))
            self.desc_edit.setPlainText(d["description"] or "")
            for combo, key in [
                (self.category_combo, "category_id"),
                (self.manufacturer_combo, "manufacturer_id"),
                (self.supplier_combo, "supplier_id"),
                (self.unit_combo, "unit_id"),
            ]:
                idx = combo.findData(d[key])
                if idx >= 0:
                    combo.setCurrentIndex(idx)
            self.old_photo_file = d["image_path"] or ""
            photo_path = os.path.join(PHOTOS_DIR, self.old_photo_file) if self.old_photo_file else PICTURE_PNG
            self.set_preview(photo_path if os.path.exists(photo_path) else PICTURE_PNG)
        finally:
            conn.close()

    def set_preview(self, path):
        pixmap = QPixmap(path)
        if pixmap.isNull():
            self.photo_label.setText("Нет фото")
        else:
            self.photo_label.setPixmap(pixmap.scaled(200, 150, Qt.AspectRatioMode.KeepAspectRatio,
                                                      Qt.TransformationMode.SmoothTransformation))

    def choose_photo(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Выберите фото", "", "Изображения (*.png *.jpg *.jpeg *.bmp)"
        )
        if not file_path:
            return
        image = Image.open(file_path)
        if image.size[0] > 300 or image.size[1] > 200:
            QMessageBox.warning(self, "Предупреждение",
                                f"Размер ({image.size[0]}×{image.size[1]}) превышает 300×200. Будет уменьшено.")
        self.selected_photo_path = file_path
        self.set_preview(file_path)

    def save_click(self):
        article = self.article_edit.text().strip()
        name = self.name_edit.text().strip()
        if not article:
            QMessageBox.warning(self, "Предупреждение", "Артикул не заполнен.")
            return
        if not name:
            QMessageBox.warning(self, "Предупреждение", "Наименование не заполнено.")
            return
        for combo, label in [
            (self.category_combo, "категорию"),
            (self.manufacturer_combo, "производителя"),
            (self.supplier_combo, "поставщика"),
            (self.unit_combo, "единицу измерения"),
        ]:
            if combo.currentData() is None:
                QMessageBox.warning(self, "Предупреждение", f"Выберите {label}.")
                return
        try:
            price = float(self.price_edit.text().strip().replace(",", "."))
            stock = int(self.stock_edit.text().strip())
            discount = float(self.discount_edit.text().strip().replace(",", "."))
        except ValueError:
            QMessageBox.critical(self, "Ошибка", "Некорректные числовые значения.")
            return
        if price < 0 or stock < 0 or discount < 0 or discount > 100:
            QMessageBox.critical(self, "Ошибка", "Значения должны быть >=0, скидка 0-100.")
            return

        photo_file = self.old_photo_file
        if self.selected_photo_path:
            os.makedirs(PHOTOS_DIR, exist_ok=True)
            ext = os.path.splitext(self.selected_photo_path)[1].lower() or ".png"
            new_name = f"uploaded_{uuid.uuid4().hex}{ext}"
            target = os.path.join(PHOTOS_DIR, new_name)
            img = Image.open(self.selected_photo_path)
            img.thumbnail((300, 200), Image.Resampling.LANCZOS)
            img.save(target)
            photo_file = new_name
            if self.old_photo_file and self.old_photo_file != "picture.png":
                old = os.path.join(PHOTOS_DIR, self.old_photo_file)
                if os.path.exists(old):
                    try:
                        os.remove(old)
                    except OSError:
                        pass

        conn = get_connection()
        try:
            cur = conn.cursor()
            params = (
                article, name, self.category_combo.currentData(),
                self.manufacturer_combo.currentData(), self.supplier_combo.currentData(),
                self.unit_combo.currentData(), price, stock, discount, photo_file,
                self.desc_edit.toPlainText().strip()
            )
            if self.product_id:
                cur.execute("""
                    UPDATE products SET article=?, name=?, category_id=?, manufacturer_id=?,
                        supplier_id=?, unit_id=?, price=?, quantity=?, discount=?,
                        image_path=?, description=? WHERE id=?
                """, params + (self.product_id,))
            else:
                cur.execute("""
                    INSERT INTO products (article, name, category_id, manufacturer_id,
                        supplier_id, unit_id, price, quantity, discount, image_path, description)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?)
                """, params)
            conn.commit()
            QMessageBox.information(self, "Успех", "Товар сохранён.")
            self.accept()
        except Exception as err:
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось сохранить: {err}")
        finally:
            conn.close()


class OrdersDialog(QDialog):
    def __init__(self, user_data, parent=None):
        super().__init__(parent)
        self.user_data = user_data
        self.selected_order_id = None
        self.setWindowTitle("Заказы — МебельОрг")
        self.resize(1050, 720)
        self.setStyleSheet(f"QDialog {{ background-color: {COLOR_MAIN_BG}; }}")
        self.setFont(QFont(FONT_FAMILY, 10))
        set_window_icon(self)

        root = QVBoxLayout(self)
        root.setContentsMargins(28, 24, 28, 24)
        root.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("Заказы")
        title.setFont(QFont(FONT_FAMILY, 19, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {COLOR_ACCENT};")
        header.addWidget(title)
        header.addStretch()

        self.user_label = QLabel(user_data['full_name'])
        self.user_label.setFont(QFont(FONT_FAMILY, 11, QFont.Weight.Bold))
        self.role_label = QLabel(f"({user_data['role_name']})")
        self.role_label.setStyleSheet("color: #555555;")
        header.addWidget(self.user_label)
        header.addWidget(self.role_label)

        btn_logout = QPushButton("Выход")
        btn_logout.setFixedHeight(38)
        btn_logout.setStyleSheet(btn_primary_style())
        btn_logout.clicked.connect(self.logout)
        header.addWidget(btn_logout)
        root.addLayout(header)

        # Кнопки админа — вертикальная группа слева через HBox
        admin_row = QHBoxLayout()
        admin_row.setSpacing(10)
        self.btn_add = QPushButton("Добавить")
        self.btn_edit = QPushButton("Изменить")
        self.btn_delete = QPushButton("Удалить")
        for btn in (self.btn_add, self.btn_edit, self.btn_delete):
            btn.setStyleSheet(btn_secondary_style())
            btn.setFixedHeight(38)
        self.btn_add.setStyleSheet(btn_primary_style())
        self.btn_add.clicked.connect(self.add_order)
        self.btn_edit.clicked.connect(self.edit_order)
        self.btn_delete.clicked.connect(self.delete_order)
        admin_row.addWidget(self.btn_add)
        admin_row.addWidget(self.btn_edit)
        admin_row.addWidget(self.btn_delete)
        admin_row.addStretch()
        root.addLayout(admin_row)

        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setStyleSheet("QScrollArea { border: none; background: transparent; }")
        self.cards_container = QWidget()
        self.cards_layout = QVBoxLayout(self.cards_container)
        self.cards_layout.setSpacing(12)
        self.cards_layout.addStretch()
        self.scroll_area.setWidget(self.cards_container)
        root.addWidget(self.scroll_area)

        is_admin = user_data['role_name'] == "Администратор"
        for btn in (self.btn_add, self.btn_edit, self.btn_delete):
            btn.setVisible(is_admin)
        self.load_orders()

    def logout(self):
        self.close()
        from UI.windows import LoginDialog, ProductsWindow
        dlg = LoginDialog()
        if dlg.exec():
            self.next_window = ProductsWindow(dlg.user_data)
            self.next_window.show()

    def load_orders(self):
        self.selected_order_id = None
        while self.cards_layout.count() > 1:
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT o.id, o.order_number, o.status, o.order_date,
                       o.delivery_date, o.pickup_code, pp.address
                FROM orders o
                LEFT JOIN pickup_points pp ON pp.id = o.pickup_point_id
                ORDER BY o.order_number
            """)
            rows = [dict(row) for row in cur.fetchall()]
            for idx, order in enumerate(reversed(rows)):
                self.cards_layout.insertWidget(idx, self.create_order_card(order))
        finally:
            conn.close()

    def create_order_card(self, order):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background: {COLOR_MAIN_BG};
                border: 1px solid #DADADA;
                border-radius: {RADIUS_MD}px;
            }}
            QFrame:hover {{ border: 2px solid {COLOR_ACCENT}; background: #FCFCFF; }}
        """)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(18, 14, 18, 14)
        layout.setSpacing(10)

        top_row = QHBoxLayout()
        status_map = {'new': 'Новый', 'completed': 'Завершён', 'cancelled': 'Отменён'}
        status_text = status_map.get(order["status"], order["status"])

        status_badge = QLabel(status_text)
        status_badge.setStyleSheet(f"""
            background-color: {COLOR_EXTRA_BG};
            color: {COLOR_ACCENT};
            border-radius: {RADIUS_MD}px;
            padding: 4px 14px;
            font-weight: bold;
        """)
        top_row.addWidget(status_badge)
        top_row.addStretch()

        delivery_badge = QLabel(f"Доставка: {order['delivery_date'] or '—'}")
        delivery_badge.setFont(QFont(FONT_FAMILY, 11, QFont.Weight.Bold))
        delivery_badge.setStyleSheet(f"color: {COLOR_TEXT};")
        top_row.addWidget(delivery_badge)
        layout.addLayout(top_row)

        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT p.article, oi.quantity FROM order_items oi
                JOIN products p ON p.id = oi.product_id WHERE oi.order_id = ?
            """, (order["id"],))
            articles_text = ", ".join(f"{r['article']} ({r['quantity']} шт.)" for r in cur.fetchall())
        finally:
            conn.close()

        articles_lbl = QLabel(articles_text or "—")
        articles_lbl.setFont(QFont(FONT_FAMILY, 12, QFont.Weight.Bold))
        articles_lbl.setWordWrap(True)
        layout.addWidget(articles_lbl)

        info_grid = QGridLayout()
        info_grid.setSpacing(6)
        for i, (lbl, val) in enumerate([
            ("Адрес", order["address"] or "—"),
            ("Дата заказа", str(order["order_date"]) if order["order_date"] else "—"),
        ]):
            key = QLabel(lbl + ":")
            key.setStyleSheet(f"color: #555; font-weight: bold;")
            val_lbl = QLabel(val)
            val_lbl.setWordWrap(True)
            info_grid.addWidget(key, i, 0)
            info_grid.addWidget(val_lbl, i, 1)
        layout.addLayout(info_grid)

        card.order_id = order["id"]

        def select_card(event, oid=order["id"]):
            for i in range(self.cards_layout.count()):
                w = self.cards_layout.itemAt(i).widget()
                if w and hasattr(w, "order_id"):
                    w.setStyleSheet(f"""
                        QFrame {{
                            background: {COLOR_MAIN_BG};
                            border: 1px solid #DADADA;
                            border-radius: {RADIUS_MD}px;
                        }}
                    """)
            card.setStyleSheet(f"""
                QFrame {{
                    background: {COLOR_MAIN_BG};
                    border: 2px solid {COLOR_ACCENT};
                    border-radius: {RADIUS_MD}px;
                }}
            """)
            self.selected_order_id = oid

        card.mousePressEvent = lambda e, oid=order["id"]: select_card(e, oid)
        card.mouseDoubleClickEvent = lambda e, oid=order["id"]: (
            self.edit_order_by_id(oid) if self.user_data['role_name'] == "Администратор" else None
        )
        return card

    def current_order_id(self):
        return self.selected_order_id

    def add_order(self):
        if self.user_data['role_name'] != "Администратор":
            return
        if OrderFormDialog(None, self.user_data).exec():
            self.load_orders()

    def edit_order(self):
        oid = self.current_order_id()
        if not oid:
            QMessageBox.warning(self, "Внимание", "Выберите заказ (кликните по карточке).")
            return
        self.edit_order_by_id(oid)

    def edit_order_by_id(self, order_id):
        if OrderFormDialog(order_id, self.user_data).exec():
            self.load_orders()

    def delete_order(self):
        oid = self.current_order_id()
        if not oid:
            QMessageBox.warning(self, "Внимание", "Выберите заказ (кликните по карточке).")
            return
        if QMessageBox.question(self, "Подтверждение", "Удалить выбранный заказ?") != QMessageBox.StandardButton.Yes:
            return
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("DELETE FROM orders WHERE id=?", (oid,))
            conn.commit()
            QMessageBox.information(self, "Успех", "Заказ удалён.")
            self.load_orders()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось удалить заказ:\n{e}")
        finally:
            conn.close()


class OrderFormDialog(QDialog):
    def __init__(self, order_id, user_data):
        super().__init__()
        self.order_id = order_id
        self.user_data = user_data
        self.setWindowTitle("Добавление заказа" if not order_id else "Редактирование заказа")
        self.setMinimumWidth(620)
        self.setMinimumHeight(480)
        self.setStyleSheet(f"QDialog {{ background-color: {COLOR_MAIN_BG}; }} {field_style()}")
        palette = self.palette()
        palette.setColor(QPalette.ColorRole.WindowText, Qt.GlobalColor.black)
        palette.setColor(QPalette.ColorRole.Text, Qt.GlobalColor.black)
        self.setPalette(palette)
        self.setFont(QFont(FONT_FAMILY, 10))
        set_window_icon(self)

        root = QVBoxLayout(self)
        root.setContentsMargins(32, 28, 32, 28)
        root.setSpacing(18)

        title = QLabel("Добавление заказа" if not order_id else "Редактирование заказа")
        title.setFont(QFont(FONT_FAMILY, 15, QFont.Weight.Bold))
        title.setStyleSheet(f"color: {COLOR_ACCENT};")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)

        form = QFrame()
        form.setStyleSheet(f"background: {COLOR_EXTRA_BG}; border-radius: {RADIUS_LG}px;")
        grid = QGridLayout(form)
        grid.setSpacing(12)
        grid.setContentsMargins(24, 20, 24, 20)
        lbl_style = f"color: {COLOR_TEXT}; font-weight: bold;"

        self.articles_edit = QLineEdit()
        self.articles_edit.setPlaceholderText("A112T4, 2, G843H5, 1")
        self.status_combo = QComboBox()
        self.status_combo.addItem("Новый", "new")
        self.status_combo.addItem("Завершён", "completed")
        self.status_combo.addItem("Отменён", "cancelled")
        self.pickup_combo = QComboBox()
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("SELECT id, address FROM pickup_points ORDER BY id")
            for r in cur.fetchall():
                self.pickup_combo.addItem(r['address'], r['id'])
        finally:
            conn.close()
        self.order_date_edit = QDateEdit()
        self.order_date_edit.setCalendarPopup(True)
        self.order_date_edit.setDisplayFormat("yyyy-MM-dd")
        self.delivery_date_edit = QDateEdit()
        self.delivery_date_edit.setCalendarPopup(True)
        self.delivery_date_edit.setDisplayFormat("yyyy-MM-dd")

        fields = [
            ("Артикулы:", self.articles_edit),
            ("Статус:", self.status_combo),
            ("Пункт выдачи:", self.pickup_combo),
            ("Дата заказа:", self.order_date_edit),
            ("Дата доставки:", self.delivery_date_edit),
        ]
        for row, (label_text, widget) in enumerate(fields):
            lbl = QLabel(label_text)
            lbl.setStyleSheet(lbl_style)
            grid.addWidget(lbl, row, 0)
            grid.addWidget(widget, row, 1)
        root.addWidget(form)

        hint = QLabel("Формат: артикул, количество через запятую. Пример: A112T4, 2, G843H5, 1")
        hint.setWordWrap(True)
        hint.setStyleSheet(f"color: {COLOR_TEXT}; font-size: 9pt;")
        root.addWidget(hint)

        btn_row = QHBoxLayout()
        btn_row.addStretch()
        btn_save = QPushButton("Сохранить")
        btn_save.setStyleSheet(btn_primary_style())
        btn_save.clicked.connect(self.save_click)
        btn_back = QPushButton("Назад")
        btn_back.setStyleSheet(btn_gray_style())
        btn_back.clicked.connect(self.reject)
        btn_row.addWidget(btn_save)
        btn_row.addWidget(btn_back)
        root.addLayout(btn_row)

        if self.order_id:
            self.load_order()
        else:
            today = QDate.currentDate()
            self.order_date_edit.setDate(today)
            self.delivery_date_edit.setDate(today.addDays(7))

    def load_order(self):
        conn = get_connection()
        try:
            cur = conn.cursor()
            cur.execute("""
                SELECT o.id, o.status, o.order_date, o.delivery_date, o.pickup_point_id
                FROM orders o WHERE o.id = ?
            """, (self.order_id,))
            row = dict(cur.fetchone())
            cur.execute("""
                SELECT p.article, oi.quantity FROM order_items oi
                JOIN products p ON p.id = oi.product_id WHERE oi.order_id = ?
            """, (self.order_id,))
            self.articles_edit.setText(", ".join(f"{r['article']}, {r['quantity']}" for r in cur.fetchall()))
            idx = self.status_combo.findData(row["status"])
            if idx >= 0:
                self.status_combo.setCurrentIndex(idx)
            idx = self.pickup_combo.findData(row["pickup_point_id"])
            if idx >= 0:
                self.pickup_combo.setCurrentIndex(idx)
            for edit, key in [(self.order_date_edit, "order_date"), (self.delivery_date_edit, "delivery_date")]:
                if row[key]:
                    dt = QDate.fromString(row[key], "yyyy-MM-dd")
                    if dt.isValid():
                        edit.setDate(dt)
        finally:
            conn.close()

    def save_click(self):
        articles_text = self.articles_edit.text().strip()
        if not articles_text:
            QMessageBox.warning(self, "Внимание", "Поле «Артикулы» не заполнено.")
            return
        tokens = [x.strip() for x in articles_text.split(",") if x.strip()]
        if len(tokens) < 2 or len(tokens) % 2 != 0:
            QMessageBox.critical(self, "Ошибка", "Артикулы задаются парами: артикул, количество.")
            return
        pairs = []
        for i in range(0, len(tokens), 2):
            try:
                qty = int(tokens[i + 1])
                if qty <= 0:
                    raise ValueError
                pairs.append((tokens[i], qty))
            except ValueError:
                QMessageBox.critical(self, "Ошибка", f"Неверное количество для «{tokens[i]}».")
                return
        conn = get_connection()
        try:
            cur = conn.cursor()
            if self.order_id:
                cur.execute("""
                    UPDATE orders SET status=?, order_date=?, delivery_date=?, pickup_point_id=? WHERE id=?
                """, (self.status_combo.currentData(),
                      self.order_date_edit.date().toString("yyyy-MM-dd"),
                      self.delivery_date_edit.date().toString("yyyy-MM-dd"),
                      self.pickup_combo.currentData(), self.order_id))
                order_id = self.order_id
                cur.execute("DELETE FROM order_items WHERE order_id=?", (order_id,))
            else:
                cur.execute("SELECT COALESCE(MAX(order_number), 0) + 1 FROM orders")
                order_number = cur.fetchone()[0]
                cur.execute("SELECT COALESCE(MAX(pickup_code), 900) + 1 FROM orders")
                pickup_code = cur.fetchone()[0]
                cur.execute("""
                    INSERT INTO orders (order_number, status, order_date, delivery_date, pickup_point_id, pickup_code)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (order_number, self.status_combo.currentData(),
                      self.order_date_edit.date().toString("yyyy-MM-dd"),
                      self.delivery_date_edit.date().toString("yyyy-MM-dd"),
                      self.pickup_combo.currentData(), pickup_code))
                order_id = cur.lastrowid
            for article, qty in pairs:
                cur.execute("SELECT id FROM products WHERE article=?", (article,))
                product_row = cur.fetchone()
                if not product_row:
                    QMessageBox.critical(self, "Ошибка", f"Артикул «{article}» не найден.")
                    return
                cur.execute("INSERT INTO order_items (order_id, product_id, quantity) VALUES (?, ?, ?)",
                            (order_id, product_row['id'], qty))
            conn.commit()
            QMessageBox.information(self, "Успех", "Заказ успешно сохранён.")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Ошибка БД", f"Не удалось сохранить заказ:\n{e}")
        finally:
            conn.close()
