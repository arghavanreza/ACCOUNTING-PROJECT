# src/account_selector.py
from PyQt6.QtWidgets import QDialog, QVBoxLayout, QTreeWidget, QTreeWidgetItem, QMessageBox, QPushButton, QHBoxLayout
from src.build_tree import build_account_tree_items

# کلاس دیالوگ انتخاب حساب
class AccountSelectorDialog(QDialog):
    def __init__(self, root_dir, hide_code=False, parent=None):
        super().__init__(parent)
        self.setWindowTitle("انتخاب حساب")
        self.resize(400, 500)
        self.selected_item = None # برای نگهداری آیتم انتخاب شده

        layout = QVBoxLayout(self)
        self.tree = QTreeWidget()
        self.tree.setHeaderLabel("کدینگ حساب‌ها")
        layout.addWidget(self.tree)
        
        # ایجاد دکمه‌های تایید و لغو
        button_layout = QHBoxLayout()
        self.ok_button = QPushButton("تایید")
        self.cancel_button = QPushButton("لغو")

        button_layout.addWidget(self.ok_button)
        button_layout.addWidget(self.cancel_button)
        layout.addLayout(button_layout)

        # اتصال دکمه‌ها به توابع
        self.ok_button.clicked.connect(lambda: self.select_account(self.tree.currentItem()))
        self.cancel_button.clicked.connect(self.reject) # reject دیالوگ را می‌بندد
        
        # ساخت و نمایش درخت حساب‌ها
        items = build_account_tree_items(root_dir, hide_code)
        self.tree.addTopLevelItems(items)

        # اتصال رویداد دابل‌کلیک برای انتخاب سریع‌تر
        self.tree.itemDoubleClicked.connect(self.select_account)

    # تابع انتخاب حساب
    def select_account(self, item: QTreeWidgetItem):
        # بررسی اینکه آیا آیتم انتخاب شده، یک حساب سطح آخر (تفصیلی) است
        if item and item.childCount() == 0:
            self.selected_item = item
            self.accept() # accept دیالوگ را با موفقیت می‌بندد
        else:
            # نمایش هشدار در صورت انتخاب یک گروه یا حساب کل
            QMessageBox.warning(self, "خطا در انتخاب", "لطفاً یک حساب تفصیلی (آخرین سطح) را انتخاب کنید.")