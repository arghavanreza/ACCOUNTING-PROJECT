# مسیر فایل: src/reports_window.py

# وارد کردن کتابخانه‌های مورد نیاز
import pandas as pd
from PyQt6.QtWidgets import (
    QMainWindow, QVBoxLayout, QWidget, QPushButton, QLabel,
    QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView, QComboBox,
    QFileDialog, QMenu, QHBoxLayout
)
from PyQt6.QtCore import Qt, QLocale
from PyQt6.QtGui import QAction
from datetime import datetime
# وارد کردن ماژول‌های داخلی پروژه
from src.custom_date_picker import ShamsiDatePicker
from src.transaction_window import TransactionWindow
from src import report_logic

# کلاس اصلی پنجره گزارشات
class ReportsWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        # تنظیمات اولیه پنجره
        self.setWindowTitle("گزارشات پیشرفته")
        self.resize(1000, 700)
        self.setLocale(QLocale(QLocale.Language.Persian, QLocale.Country.Iran))
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        
        self.edit_window = None

        # ویجت مرکزی و چیدمان اصلی
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QVBoxLayout(central_widget)

        # بخش کنترل‌ها در بالای پنجره
        controls_layout = QHBoxLayout()
        self.report_type_combo = QComboBox()
        self.report_type_combo.addItems([
            "مرور حساب‌ها (دفتر کل)", "تراز آزمایشی (۴ ستونی)", "صورت سود و زیان", "ترازنامه"
        ])
        self.from_date_picker = ShamsiDatePicker()
        self.to_date_picker = ShamsiDatePicker()
        self.refresh_button = QPushButton("نمایش گزارش")
        self.export_button = QPushButton("خروجی اکسل")

        # افزودن ویجت‌ها به چیدمان کنترل‌ها
        controls_layout.addWidget(QLabel("نوع گزارش:"))
        controls_layout.addWidget(self.report_type_combo)
        controls_layout.addWidget(QLabel("از تاریخ:"))
        controls_layout.addWidget(self.from_date_picker)
        controls_layout.addWidget(QLabel("تا تاریخ:"))
        controls_layout.addWidget(self.to_date_picker)
        controls_layout.addWidget(self.refresh_button)
        controls_layout.addWidget(self.export_button)
        layout.addLayout(controls_layout)

        # جدول نمایش نتایج گزارش
        self.table = QTableWidget()
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.table.customContextMenuRequested.connect(self.show_context_menu)
        layout.addWidget(self.table)
        
        # اتصال دکمه‌ها به توابع مربوطه
        self.refresh_button.clicked.connect(self.load_report_data)
        self.export_button.clicked.connect(self.export_to_excel)

    # تابع بارگذاری داده‌های گزارش بر اساس انتخاب کاربر
    def load_report_data(self):
        try:
            # خواندن و آماده‌سازی داده‌ها
            df = pd.read_excel("src/transactions.xlsx")
            df['تاریخ'] = pd.to_datetime(df['تاریخ'], errors='coerce')
            df.dropna(subset=['تاریخ'], inplace=True)
            
            # دریافت بازه زمانی از کاربر
            start_date = self.from_date_picker.getDateTime()
            end_date = self.to_date_picker.getDateTime()
            end_date_with_time = datetime(end_date.year, end_date.month, end_date.day, 23, 59, 59)

            # فیلتر کردن داده‌ها
            filtered_df = df[(df['تاریخ'] >= start_date) & (df['تاریخ'] <= end_date_with_time)]
            report_type = self.report_type_combo.currentText()

            # فراخوانی تابع مربوط به هر گزارش
            if report_type == "مرور حساب‌ها (دفتر کل)":
                self.display_general_ledger(filtered_df)
            elif report_type == "تراز آزمایشی (۴ ستونی)":
                self.display_trial_balance(filtered_df)
            elif report_type == "صورت سود و زیان":
                self.display_income_statement(filtered_df)
            elif report_type == "ترازنامه":
                self.display_balance_sheet(df, end_date_with_time)
        except FileNotFoundError:
            QMessageBox.warning(self, "خطا", "فایل تراکنش‌ها (transactions.xlsx) پیدا نشد.")
        except Exception as e:
            QMessageBox.critical(self, "خطا در بارگذاری گزارش", f"خطایی رخ داد:\n{e}")

    # تابع نمایش منوی راست‌کلیک (برای ویرایش و حذف سند)
    def show_context_menu(self, pos):
        if self.report_type_combo.currentText() != "مرور حساب‌ها (دفتر کل)": return
        row = self.table.rowAt(pos.y())
        if row < 0: return

        # ایجاد منو و گزینه‌های آن
        menu = QMenu()
        edit_action = QAction("ویرایش سند", self)
        delete_action = QAction("حذف سند", self)
        menu.addAction(edit_action)
        menu.addAction(delete_action)
        
        action = menu.exec(self.table.mapToGlobal(pos))
        if not action: return

        item = self.table.item(row, 0) # دریافت شناسه سند
        if not item: return
        
        transaction_id = item.text()
        
        if action == edit_action: self.edit_transaction(transaction_id)
        elif action == delete_action: self.delete_transaction(transaction_id)

    # تابع باز کردن پنجره ویرایش سند
    def edit_transaction(self, transaction_id):
        self.edit_window = TransactionWindow(transaction_id=transaction_id)
        self.edit_window.show()

    # تابع حذف سند
    def delete_transaction(self, transaction_id):
        reply = QMessageBox.question(self, "تایید حذف", f"آیا از حذف سند با شناسه {transaction_id} اطمینان دارید؟",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            try:
                df = pd.read_excel("src/transactions.xlsx")
                df['شناسه'] = df['شناسه'].astype(str)
                df = df[df['شناسه'] != transaction_id]
                df.to_excel("src/transactions.xlsx", index=False)
                QMessageBox.information(self, "موفقیت", "سند با موفقیت حذف شد.")
                self.load_report_data() # بارگذاری مجدد گزارش
            except Exception as e:
                QMessageBox.critical(self, "خطا", f"خطایی در هنگام حذف سند رخ داد:\n{e}")

    # تابع نمایش گزارش "دفتر کل"
    def display_general_ledger(self, df):
        df_display = df.sort_values(by='تاریخ').copy()
        df_display['تاریخ'] = df_display['تاریخ'].dt.strftime('%Y-%m-%d %H:%M')
        headers = ["شناسه", "تاریخ", "کد بدهکار", "کد بستانکار", "مبلغ", "شرح"]
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.setRowCount(len(df_display))
        
        for row_idx, row_data in enumerate(df_display.itertuples(index=False)):
            for col_idx, cell_data in enumerate(row_data):
                self.table.setItem(row_idx, col_idx, QTableWidgetItem(str(cell_data)))
        
        # 1. تنظیم عرض ستون‌ها
        h_header = self.table.horizontalHeader()
        h_header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        h_header.setStretchLastSection(True)
        # 2. ثابت کردن ارتفاع هدر عمودی (شماره ردیف‌ها)
        v_header = self.table.verticalHeader()
        v_header.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        v_header.setDefaultSectionSize(28) # یک ارتفاع ثابت و مناسب برای ردیف‌ها

    # تابع نمایش گزارش "تراز آزمایشی"
    def display_trial_balance(self, df):
        report_data, totals = report_logic.calculate_trial_balance(df)
        headers = ["کد حساب", "گردش بدهکار", "گردش بستانکار", "مانده بدهکار", "مانده بستانکار"]
        self.table.setColumnCount(len(headers))
        self.table.setHorizontalHeaderLabels(headers)
        self.table.setRowCount(len(report_data) + 1)
        
        for i, row in enumerate(report_data):
            self.table.setItem(i, 0, QTableWidgetItem(row["کد حساب"]))
            self.table.setItem(i, 1, QTableWidgetItem(f"{row['گردش بدهکار']:,.0f}"))
            self.table.setItem(i, 2, QTableWidgetItem(f"{row['گردش بستانکار']:,.0f}"))
            self.table.setItem(i, 3, QTableWidgetItem(f"{row['مانده بدهکار']:,.0f}"))
            self.table.setItem(i, 4, QTableWidgetItem(f"{row['مانده بستانکار']:,.0f}"))

        total_row_idx = len(report_data)
        self.table.setItem(total_row_idx, 0, QTableWidgetItem(totals["کد حساب"]))
        self.table.setItem(total_row_idx, 1, QTableWidgetItem(f"{totals['گردش بدهکار']:,.0f}"))
        self.table.setItem(total_row_idx, 2, QTableWidgetItem(f"{totals['گردش بستانکار']:,.0f}"))
        self.table.setItem(total_row_idx, 3, QTableWidgetItem(f"{totals['مانده بدهکار']:,.0f}"))
        self.table.setItem(total_row_idx, 4, QTableWidgetItem(f"{totals['مانده بستانکار']:,.0f}"))
        
        h_header = self.table.horizontalHeader()
        h_header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        h_header.setStretchLastSection(True)
        v_header = self.table.verticalHeader()
        v_header.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        v_header.setDefaultSectionSize(28)
        
    # تابع نمایش گزارش "صورت سود و زیان"
    def display_income_statement(self, df):
        income_items, total_income, expense_items, total_expense, net_profit = report_logic.calculate_income_statement(df)
        self.table.clear()
        self.table.setColumnCount(2)
        self.table.setHorizontalHeaderLabels(["شرح", "مبلغ"])
        self.table.setRowCount(len(income_items) + len(expense_items) + 4)
        
        row = 0
        self.table.setItem(row, 0, QTableWidgetItem("درآمدها")); row += 1
        for item in income_items:
            self.table.setItem(row, 0, QTableWidgetItem(item["شرح"]))
            self.table.setItem(row, 1, QTableWidgetItem(f"{item['مبلغ']:,.0f}")); row += 1
        self.table.setItem(row, 0, QTableWidgetItem("جمع درآمدها"))
        self.table.setItem(row, 1, QTableWidgetItem(f"{total_income:,.0f}")); row += 1

        self.table.setItem(row, 0, QTableWidgetItem("هزینه‌ها")); row += 1
        for item in expense_items:
            self.table.setItem(row, 0, QTableWidgetItem(item["شرح"]))
            self.table.setItem(row, 1, QTableWidgetItem(f"{item['مبلغ']:,.0f}")); row += 1
        self.table.setItem(row, 0, QTableWidgetItem("جمع هزینه‌ها"))
        self.table.setItem(row, 1, QTableWidgetItem(f"{total_expense:,.0f}")); row += 1
        
        self.table.setItem(row, 0, QTableWidgetItem("سود (زیان) خالص"))
        self.table.setItem(row, 1, QTableWidgetItem(f"{net_profit:,.0f}"))

        h_header = self.table.horizontalHeader()
        h_header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        h_header.setStretchLastSection(True)
        v_header = self.table.verticalHeader()
        v_header.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        v_header.setDefaultSectionSize(28)

    # تابع نمایش گزارش "ترازنامه"
    def display_balance_sheet(self, df, end_date):
        assets, total_assets, liabilities, equity, total_liabilities_and_equity = report_logic.calculate_balance_sheet(df, end_date)
        self.table.clear()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["دارایی‌ها", "مبلغ", "بدهی‌ها و حقوق صاحبان سهام", "مبلغ"])
        num_rows = max(len(assets), len(liabilities) + len(equity) + 1)
        self.table.setRowCount(num_rows + 2)
        
        for i, item in enumerate(assets):
            self.table.setItem(i, 0, QTableWidgetItem(item["شرح"]))
            self.table.setItem(i, 1, QTableWidgetItem(f"{item['مبلغ']:,.0f}"))
            
        row = 0
        for item in liabilities:
            self.table.setItem(row, 2, QTableWidgetItem(item["شرح"]))
            self.table.setItem(row, 3, QTableWidgetItem(f"{item['مبلغ']:,.0f}")); row += 1
        
        if equity:
            self.table.setItem(row, 2, QTableWidgetItem("--- حقوق صاحبان سهام ---")); row += 1
            for item in equity:
                self.table.setItem(row, 2, QTableWidgetItem(item["شرح"]))
                self.table.setItem(row, 3, QTableWidgetItem(f"{item['مبلغ']:,.0f}")); row += 1
            
        total_row = num_rows + 1
        self.table.setItem(total_row, 0, QTableWidgetItem("جمع دارایی‌ها"))
        self.table.setItem(total_row, 1, QTableWidgetItem(f"{total_assets:,.0f}"))
        self.table.setItem(total_row, 2, QTableWidgetItem("جمع بدهی‌ها و حقوق صاحبان سهام"))
        self.table.setItem(total_row, 3, QTableWidgetItem(f"{total_liabilities_and_equity:,.0f}"))
        
        h_header = self.table.horizontalHeader()
        h_header.setSectionResizeMode(QHeaderView.ResizeMode.ResizeToContents)
        h_header.setStretchLastSection(True)
        v_header = self.table.verticalHeader()
        v_header.setSectionResizeMode(QHeaderView.ResizeMode.Fixed)
        v_header.setDefaultSectionSize(28)

    # تابع ذخیره گزارش در فایل اکسل
    def export_to_excel(self):
        if self.table.rowCount() == 0:
            QMessageBox.warning(self, "خطا", "جدول خالی است. ابتدا یک گزارش تهیه کنید.")
            return
        
        path, _ = QFileDialog.getSaveFileName(self, "ذخیره فایل اکسل", "", "Excel Files (*.xlsx)")
        if not path:
            return

        try:
            columns = [self.table.horizontalHeaderItem(i).text() for i in range(self.table.columnCount())]
            data = []
            for row in range(self.table.rowCount()):
                row_data = []
                for col in range(self.table.columnCount()):
                    item = self.table.item(row, col)
                    row_data.append(item.text() if item else '')
                data.append(row_data)
                
            df = pd.DataFrame(data, columns=columns)
            df.to_excel(path, index=False)
            QMessageBox.information(self, "موفقیت", f"گزارش با موفقیت در فایل زیر ذخیره شد:\n{path}")
        except Exception as e:
            QMessageBox.critical(self, "خطا در ذخیره‌سازی", f"خطایی رخ داد:\n{e}")