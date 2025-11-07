# مسیر فایل: src/accounts_window.py
import sys
import pandas as pd
from PyQt6.QtWidgets import (
    QMainWindow, QVBoxLayout, QWidget, QPushButton, QMessageBox,
    QTreeWidget, QTreeWidgetItem, QHBoxLayout, QDialog, QLineEdit,
    QFormLayout, QDialogButtonBox, QLabel
)
from PyQt6.QtCore import Qt, QLocale
from src.build_tree import build_account_tree_items

class AccountDialog(QDialog):
    def __init__(self, parent=None, account_code=None, account_name=None):
        super().__init__(parent)
        self.setWindowTitle("اطلاعات حساب")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        
        self.code_input = QLineEdit(account_code)
        self.name_input = QLineEdit(account_name)
        
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        button_box.accepted.connect(self.accept)
        button_box.rejected.connect(self.reject)
        
        form_layout = QFormLayout(self)
        form_layout.addRow("کد حساب:", self.code_input)
        form_layout.addRow("نام حساب:", self.name_input)
        form_layout.addWidget(button_box)

    def get_data(self):
        return self.code_input.text().strip(), self.name_input.text().strip()

class AccountsWindow(QMainWindow):
    ACCOUNTS_FILE_PATH = "src/accounts.xlsx" # مسیر فایل اکسل

    def __init__(self):
        super().__init__()
        self.setWindowTitle("مدیریت سرفصل‌های حسابداری")
        self.resize(600, 700)
        self.setLocale(QLocale(QLocale.Language.Persian, QLocale.Country.Iran))
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)

        button_layout = QHBoxLayout()
        self.add_button = QPushButton("حساب جدید")
        self.edit_button = QPushButton("ویرایش حساب")
        self.delete_button = QPushButton("حذف حساب")
        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.edit_button)
        button_layout.addWidget(self.delete_button)
        main_layout.addLayout(button_layout)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabel("کدینگ حساب‌ها")
        main_layout.addWidget(self.tree)

        self.add_button.clicked.connect(self.add_account)
        self.edit_button.clicked.connect(self.edit_account)
        self.delete_button.clicked.connect(self.delete_account)

        self.load_accounts()

    def load_accounts(self):
        self.tree.clear()
        tree_items = build_account_tree_items(self.ACCOUNTS_FILE_PATH)
        self.tree.addTopLevelItems(tree_items)
        self.tree.expandAll()

    def add_account(self):
        dialog = AccountDialog(self)
        if dialog.exec():
            code, name = dialog.get_data()
            if not code or not name:
                QMessageBox.warning(self, "خطا", "کد و نام حساب نمی‌توانند خالی باشند.")
                return

            try:
                df = pd.read_excel(self.ACCOUNTS_FILE_PATH)
                if int(code) in df['کد حساب'].values:
                    QMessageBox.warning(self, "خطا", "کد حساب تکراری است.")
                    return
                
                new_row = pd.DataFrame({'کد حساب': [code], 'نام حساب': [name]})
                df = pd.concat([df, new_row], ignore_index=True)
                # --- START OF CORRECTION ---
                df.to_excel(self.ACCOUNTS_FILE_PATH, index=False)
                # --- END OF CORRECTION ---
                self.load_accounts()
                QMessageBox.information(self, "موفقیت", "حساب جدید با موفقیت اضافه شد.")
            except Exception as e:
                QMessageBox.critical(self, "خطا", f"خطایی در افزودن حساب رخ داد:\n{e}")

    def edit_account(self):
        selected_item = self.tree.currentItem()
        if not selected_item:
            QMessageBox.warning(self, "خطا", "لطفاً یک حساب برای ویرایش انتخاب کنید.")
            return

        full_text = selected_item.text(0)
        try:
            code, name = full_text.split('-', 1)
            code = code.strip()
            name = name.strip()
        except ValueError:
            QMessageBox.warning(self, "خطا", "این آیتم قابل ویرایش نیست.")
            return

        dialog = AccountDialog(self, account_code=code, account_name=name)
        if dialog.exec():
            new_code, new_name = dialog.get_data()
            if not new_code or not new_name:
                QMessageBox.warning(self, "خطا", "کد و نام حساب نمی‌توانند خالی باشند.")
                return
            
            try:
                df = pd.read_excel(self.ACCOUNTS_FILE_PATH)
                if int(new_code) != int(code) and int(new_code) in df['کد حساب'].values:
                    QMessageBox.warning(self, "خطا", "کد حساب جدید تکراری است.")
                    return
                
                index = df[df['کد حساب'] == int(code)].index
                if not index.empty:
                    df.loc[index, 'کد حساب'] = int(new_code)
                    df.loc[index, 'نام حساب'] = new_name
                    df.to_excel(self.ACCOUNTS_FILE_PATH, index=False)
                    self.load_accounts()
                    QMessageBox.information(self, "موفقیت", "حساب با موفقیت ویرایش شد.")
                else:
                    QMessageBox.warning(self, "خطا", "حساب مورد نظر یافت نشد.")
            except Exception as e:
                QMessageBox.critical(self, "خطا", f"خطایی در ویرایش حساب رخ داد:\n{e}")

    def delete_account(self):
        selected_item = self.tree.currentItem()
        if not selected_item:
            QMessageBox.warning(self, "خطا", "لطفاً یک حساب برای حذف انتخاب کنید.")
            return
        
        if selected_item.childCount() > 0:
            QMessageBox.warning(self, "خطا", "امکان حذف گروه‌های حساب وجود ندارد.")
            return

        full_text = selected_item.text(0)
        code, name = full_text.split('-', 1)
        code = code.strip()

        reply = QMessageBox.question(self, "تایید حذف", f"آیا از حذف حساب '{name}' اطمینان دارید؟",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                     QMessageBox.StandardButton.No)
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                trans_df = pd.read_excel("src/transactions.xlsx")
                if code in trans_df['کد بدهکار'].astype(str).values or code in trans_df['کد بستانکار'].astype(str).values:
                    QMessageBox.critical(self, "خطا", "این حساب در اسناد مالی استفاده شده و قابل حذف نیست.")
                    return
                
                acc_df = pd.read_excel(self.ACCOUNTS_FILE_PATH)
                acc_df = acc_df[acc_df['کد حساب'] != int(code)]
                acc_df.to_excel(self.ACCOUNTS_FILE_PATH, index=False)
                self.load_accounts()
                QMessageBox.information(self, "موفقیت", "حساب با موفقیت حذف شد.")
            except FileNotFoundError:
                 QMessageBox.warning(self, "فایل یافت نشد", "فایل تراکنش‌ها برای بررسی یافت نشد.")
            except Exception as e:
                QMessageBox.critical(self, "خطا", f"خطایی در هنگام حذف حساب رخ داد:\n{e}")