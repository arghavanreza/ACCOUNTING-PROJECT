# src/transaction_window.py
# وارد کردن کتابخانه‌های مورد نیاز
import pandas as pd
from PyQt6.QtWidgets import (
    QMainWindow, QVBoxLayout, QWidget, QPushButton, QLabel,
    QLineEdit, QTextEdit, QHBoxLayout, QMessageBox
)
from PyQt6.QtCore import Qt, QLocale
# وارد کردن ماژول‌های داخلی
from src.account_selector import AccountSelectorDialog
from src.timestamp_func import generate_transaction_code
from src.custom_date_picker import ShamsiDatePicker

# کلاس پنجره ثبت/ویرایش سند
class TransactionWindow(QMainWindow):
    def __init__(self, transaction_id=None):
        super().__init__()
        # تشخیص حالت ویرایش یا ثبت جدید
        self.is_edit_mode = transaction_id is not None
        self.transaction_id = transaction_id
        
        # تنظیم عنوان پنجره بر اساس حالت
        title = "ویرایش سند حسابداری" if self.is_edit_mode else "ثبت سند حسابداری"
        self.setWindowTitle(title)
        self.resize(600, 400)
        # تنظیمات فارسی‌سازی
        self.setLocale(QLocale(QLocale.Language.Persian, QLocale.Country.Iran))
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        # ایجاد ویجت اصلی و چیدمان
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # بخش انتخاب حساب بدهکار
        self.debtor_button = QPushButton("➕ انتخاب حساب بدهکار")
        layout.addWidget(self.debtor_button)
        debtor_layout = QHBoxLayout()
        self.debtor_icon = QLabel() # آیکون
        self.debtor_text = QLabel("حسابی انتخاب نشده") # متن
        self.debtor_text.setStyleSheet("font-size: 15px; margin: 10px;")
        debtor_layout.addWidget(self.debtor_icon)
        debtor_layout.addWidget(self.debtor_text)
        layout.addLayout(debtor_layout)

        # بخش انتخاب حساب بستانکار
        self.creditor_button = QPushButton("➖ انتخاب حساب بستانکار")
        layout.addWidget(self.creditor_button)
        creditor_layout = QHBoxLayout()
        self.creditor_icon = QLabel()
        self.creditor_text = QLabel("حسابی انتخاب نشده")
        self.creditor_text.setStyleSheet("font-size: 14px; margin: 5px;")
        creditor_layout.addWidget(self.creditor_icon)
        creditor_layout.addWidget(self.creditor_text)
        layout.addLayout(creditor_layout)

        # اتصال دکمه‌ها به تابع انتخاب حساب
        self.debtor_button.clicked.connect(lambda: self.select_account("debit"))
        self.creditor_button.clicked.connect(lambda: self.select_account("credit"))

        # فیلد ورودی مبلغ
        self.amount_label = QLabel("مبلغ: ")
        layout.addWidget(self.amount_label)
        self.amount_input = QLineEdit()
        self.amount_input.setPlaceholderText("0")
        self.amount_input.textChanged.connect(self.format_amount_input) # برای جدا کردن سه‌رقم سه‌رقم
        layout.addWidget(self.amount_input)

        # فیلد انتخاب تاریخ (با استفاده از انتخاب‌گر تاریخ شمسی)
        self.date_label = QLabel("تاریخ سند: ")
        layout.addWidget(self.date_label)
        self.date_input = ShamsiDatePicker()
        layout.addWidget(self.date_input)

        # فیلد ورودی شرح سند
        self.description_label = QLabel("شرح سند: ")
        layout.addWidget(self.description_label)
        self.description_input = QTextEdit()
        layout.addWidget(self.description_input)

        # دکمه ثبت نهایی
        button_text = "ثبت تغییرات" if self.is_edit_mode else "ثبت سند"
        self.submit_button = QPushButton(button_text)
        self.submit_button.setStyleSheet("font-size: 16px; padding: 10px;")
        layout.addWidget(self.submit_button)
        self.submit_button.clicked.connect(self.save_transaction)
        
        # اگر در حالت ویرایش هستیم، اطلاعات سند را بارگذاری کن
        if self.is_edit_mode:
            self.load_transaction_data()

    # تابع فرمت کردن ورودی مبلغ (جداسازی سه‌رقم سه‌رقم)
    def format_amount_input(self, text):
        try:
            if text:
                number_text = text.replace(",", "")
                number = int(number_text)
                formatted_text = "{:,}".format(number)
                # جلوگیری از حلقه بی‌نهایت با قطع و وصل سیگنال
                self.amount_input.blockSignals(True)
                self.amount_input.setText(formatted_text)
                self.amount_input.blockSignals(False)
                # قرار دادن نشانگر در انتهای متن
                self.amount_input.setCursorPosition(len(formatted_text))
        except ValueError:
            pass # در صورت وارد کردن کاراکتر غیرعددی، نادیده بگیر

    # تابع ذخیره تراکنش
    def save_transaction(self):
        # دریافت اطلاعات از فیلدهای ورودی
        debtor = self.debtor_text.text().split(': ')[-1]
        creditor = self.creditor_text.text().split(': ')[-1]
        amount_str = self.amount_input.text().replace(",", "")
        date_obj = self.date_input.getDateTime()
        date_str = date_obj.strftime("%Y-%m-%d %H:%M:%S") if date_obj else ""
        description = self.description_input.toPlainText()
        
        # اعتبارسنجی ورودی‌ها
        if 'حسابی انتخاب نشده' in debtor or 'حسابی انتخاب نشده' in creditor:
            QMessageBox.warning(self, "خطا", "لطفاً حساب بدهکار و بستانکار را مشخص کنید.")
            return
        if not amount_str or float(amount_str) == 0:
            QMessageBox.warning(self, "خطا", "مبلغ نمی‌تواند صفر یا خالی باشد.")
            return
        if not description.strip():
            QMessageBox.warning(self, "خطا", "شرح سند نمی‌تواند خالی باشد.")
            return

        amount = float(amount_str)
        
        try:
            # خواندن فایل اکسل
            df = pd.read_excel("src/transactions.xlsx")
            # اطمینان از رشته بودن ستون‌های کد و شناسه
            df['کد بدهکار'] = df['کد بدهکار'].astype(str)
            df['کد بستانکار'] = df['کد بستانکار'].astype(str)
            df['شناسه'] = df['شناسه'].astype(str)
            
            # استخراج کد حساب‌ها
            debtor_code = debtor.split('-')[0].strip()
            creditor_code = creditor.split('-')[0].strip()

            # اگر در حالت ویرایش هستیم
            if self.is_edit_mode:
                index = df[df['شناسه'] == self.transaction_id].index
                if not index.empty:
                    # به‌روزرسانی اطلاعات سطر مربوطه
                    df.loc[index, 'تاریخ'] = date_str
                    df.loc[index, 'کد بدهکار'] = debtor_code
                    df.loc[index, 'کد بستانکار'] = creditor_code
                    df.loc[index, 'مبلغ'] = amount
                    df.loc[index, 'شرح'] = description
                    message = "سند با موفقیت ویرایش شد."
                else:
                    QMessageBox.critical(self, "خطا", "سند مورد نظر برای ویرایش یافت نشد.")
                    return
            # اگر در حالت ثبت سند جدید هستیم
            else:
                document_number = generate_transaction_code() # ایجاد شناسه یکتا
                # ایجاد سطر جدید و اضافه‌کردن آن به دیتافریم
                new_row = pd.DataFrame([[document_number, date_str, debtor_code, creditor_code, amount, description]], columns=df.columns)
                df = pd.concat([df, new_row], ignore_index=True)
                message = f"سند با شماره {document_number} با موفقیت ذخیره شد."
            
            # ذخیره تغییرات در فایل اکسل
            df.to_excel("src/transactions.xlsx", index=False)
            QMessageBox.information(self, "موفقیت", message)
            self.close() # بستن پنجره پس از موفقیت
        except Exception as e:
            QMessageBox.critical(self, "خطای ذخیره‌سازی", f"خطایی در زمان کار با فایل اکسل رخ داد:\n{e}")

    # تابع باز کردن دیالوگ انتخاب حساب
    def select_account(self, account_type):
        dialog = AccountSelectorDialog("src/accounts.xlsx", hide_code=False, parent=self)
        if dialog.exec(): # اگر کاربر دیالوگ را تایید کرد
            item = dialog.selected_item
            if item:
                full_text = item.text(0)
                icon = item.icon(0)
                # نمایش حساب انتخاب شده بر اساس نوع (بدهکار/بستانکار)
                if account_type == "debit":
                    self.debtor_icon.setPixmap(icon.pixmap(24, 24))
                    self.debtor_text.setText(f"🟢 بدهکار: {full_text}")
                else:
                    self.creditor_icon.setPixmap(icon.pixmap(24, 24))
                    self.creditor_text.setText(f"🔴 بستانکار: {full_text}")
    
    # تابع بارگذاری اطلاعات یک سند برای ویرایش
    def load_transaction_data(self):
        try:
            # خواندن اطلاعات تراکنش‌ها و حساب‌ها
            df = pd.read_excel("src/transactions.xlsx")
            df['شناسه'] = df['شناسه'].astype(str)
            
            accounts_df = pd.read_excel("src/accounts.xlsx")
            accounts_df['کد حساب'] = accounts_df['کد حساب'].astype(str)
            # ایجاد یک دیکشنری برای دسترسی سریع به نام حساب‌ها از روی کد
            accounts_map = dict(zip(accounts_df['کد حساب'], accounts_df['نام حساب']))

            # پیدا کردن اطلاعات سند مورد نظر
            transaction_data = df[df['شناسه'] == self.transaction_id].iloc[0]
            
            debtor_code = str(transaction_data['کد بدهکار'])
            creditor_code = str(transaction_data['کد بستانکار'])
            
            # پیدا کردن نام حساب‌ها
            debtor_name = accounts_map.get(debtor_code, "")
            creditor_name = accounts_map.get(creditor_code, "")

            # قرار دادن اطلاعات در فیلدهای ورودی
            self.debtor_text.setText(f"🟢 بدهکار: {debtor_code} - {debtor_name}")
            self.creditor_text.setText(f"🔴 بستانکار: {creditor_code} - {creditor_name}")
            
            amount_value = transaction_data['مبلغ']
            self.amount_input.setText(f"{amount_value:,.0f}")

            self.description_input.setText(transaction_data['شرح'])
            
            date_time_obj = pd.to_datetime(transaction_data['تاریخ'])
            self.date_input.setDateTime(date_time_obj)
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"امکان بارگذاری اطلاعات سند وجود ندارد.\n{e}")
            self.close()