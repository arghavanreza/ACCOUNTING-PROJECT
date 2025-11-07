# src/account_dialog.py
from PyQt6.QtWidgets import (
    QDialog, QLineEdit, QFormLayout, QDialogButtonBox
)
from PyQt6.QtCore import Qt

# کلاس دیالوگ اطلاعات حساب
class AccountDialog(QDialog):
    def __init__(self, parent=None, account_code=None, account_name=None):
        super().__init__(parent)
        self.setWindowTitle("اطلاعات حساب")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        
        # فیلدهای ورودی با مقادیر اولیه (در حالت ویرایش)
        self.code_input = QLineEdit(account_code)
        self.name_input = QLineEdit(account_name)
        
        # دکمه‌های استاندارد تایید و لغو
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        button_box.accepted.connect(self.accept) # بستن موفقیت‌آمیز
        button_box.rejected.connect(self.reject) # بستن و لغو عملیات
        
        # چیدمان فرم برای نمایش لیبل و فیلد ورودی
        form_layout = QFormLayout(self)
        form_layout.addRow("کد حساب:", self.code_input)
        form_layout.addRow("نام حساب:", self.name_input)
        form_layout.addWidget(button_box)

    # تابعی برای بازگرداندن داده‌های وارد شده توسط کاربر
    def get_data(self):
        # .strip() برای حذف فاصله‌های خالی احتمالی از ابتدا و انتها
        return self.code_input.text().strip(), self.name_input.text().strip()