# main.py
# وارد کردن کتابخانه‌های مورد نیاز
import sys
import pandas as pd
import shutil
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QVBoxLayout, QWidget,
    QPushButton, QLabel, QHBoxLayout, QMessageBox, QFileDialog, QGridLayout
)
from PyQt6.QtCore import Qt, QLocale
from datetime import datetime

# وارد کردن ماژول‌های داخلی پروژه
from src.transaction_window import TransactionWindow
from src.reports_window import ReportsWindow
from src.accounts_window import AccountsWindow
from src.utils import get_persian_font, reshape
from src.matplotlib_canvas import MatplotlibCanvas
import jdatetime

# کلاس اصلی داشبورد که از QMainWindow ارث‌بری می‌کند
class Dashboard(QMainWindow):
    def __init__(self):
        super().__init__()
        # تنظیمات اولیه پنجره اصلی
        self.setWindowTitle("داشبورد مدیریتی - نرم افزار حسابداری")
        self.resize(1100, 700)
        # تنظیم زبان و چیدمان راست به چپ برای پشتیبانی از فارسی
        self.setLocale(QLocale(QLocale.Language.Persian, QLocale.Country.Iran))
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

        # نمونه‌سازی پنجره‌ها برای جلوگیری از باز شدن چندباره
        self.transaction_window_instance = None
        self.reports_window_instance = None
        self.accounts_window_instance = None

        # ایجاد ویجت اصلی و چیدمان آن
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        main_layout = QHBoxLayout(main_widget)

        # بخش منوی اصلی در سمت راست
        menu_layout = QVBoxLayout()
        menu_layout.setSpacing(15)
        title_label = QLabel("منوی اصلی")
        title_label.setStyleSheet("font-size: 20px; font-weight: bold; padding-bottom: 10px;")
        menu_layout.addWidget(title_label)
        
        # ایجاد دکمه‌های منو
        self.dashboard_button = QPushButton("داشبورد")
        self.transaction_button = QPushButton("ثبت / ویرایش سند")
        self.reports_button = QPushButton("مشاهده گزارشات")
        self.accounts_button = QPushButton("مدیریت سرفصل‌ها")
        self.backup_button = QPushButton("تهیه نسخه پشتیبان")
        self.restore_button = QPushButton("بازیابی اطلاعات")

        # افزودن دکمه‌ها به لیست برای اعمال استایل یکسان
        buttons = [self.dashboard_button, self.transaction_button, self.reports_button, 
                   self.accounts_button, self.backup_button, self.restore_button]
        for btn in buttons:
            btn.setStyleSheet("font-size: 16px; padding: 12px; text-align: right;")
            menu_layout.addWidget(btn)
        
        menu_layout.addStretch() # اضافه کردن فضای خالی در انتهای منو
        menu_widget = QWidget()
        menu_widget.setLayout(menu_layout)
        menu_widget.setFixedWidth(250)
        main_layout.addWidget(menu_widget)

        # بخش داشبورد در سمت چپ
        dashboard_layout = QGridLayout()
        self.income_expense_chart = MatplotlibCanvas(self) # نمودار درآمد و هزینه
        # ایجاد لیبل‌ها برای نمایش اطلاعات خلاصه
        self.bank_balance_label = QLabel("بارگذاری...")
        self.cash_balance_label = QLabel("بارگذاری...")
        self.today_docs_label = QLabel("بارگذاری...")
        
        # اعمال استایل به لیبل‌ها
        for label in [self.bank_balance_label, self.cash_balance_label, self.today_docs_label]:
            label.setStyleSheet("font-size: 18px; background-color: #f0f0f0; padding: 15px; border-radius: 8px;")
            label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # چیدمان ویجت‌های داشبورد
        dashboard_layout.addWidget(self.income_expense_chart, 0, 0, 1, 3)
        dashboard_layout.addWidget(self.bank_balance_label, 1, 0)
        dashboard_layout.addWidget(self.cash_balance_label, 1, 1)
        dashboard_layout.addWidget(self.today_docs_label, 1, 2)
        main_layout.addLayout(dashboard_layout)

        # اتصال دکمه‌ها به توابع مربوطه
        self.dashboard_button.clicked.connect(self.load_dashboard_data)
        self.transaction_button.clicked.connect(self.open_transaction_window)
        self.reports_button.clicked.connect(self.open_reports_window)
        self.accounts_button.clicked.connect(self.open_accounts_window)
        self.backup_button.clicked.connect(self.backup_data)
        self.restore_button.clicked.connect(self.restore_data)

        # بارگذاری اولیه اطلاعات داشبورد
        self.load_dashboard_data()

    # تابع بارگذاری اطلاعات داشبورد
    def load_dashboard_data(self):
        try:
            # خواندن اطلاعات از فایل اکسل تراکنش‌ها
            df = pd.read_excel("src/transactions.xlsx")
            df['تاریخ'] = pd.to_datetime(df['تاریخ'], errors='coerce')
            
            # رسم نمودار درآمد و هزینه
            self.plot_income_expense(df)
            
            # محاسبه مانده حساب‌ها
            balances = self.calculate_balances(df)
            
            # محاسبه موجودی بانک و صندوق
            bank_balance = balances.get('111002', 0) + balances.get('111003', 0)
            cash_balance = balances.get('111001', 0)
            
            # نمایش اطلاعات در لیبل‌ها
            self.bank_balance_label.setText(f"موجودی بانک‌ها\n{bank_balance:,.0f}")
            self.cash_balance_label.setText(f"موجودی صندوق\n{cash_balance:,.0f}")

            # شمارش اسناد ثبت شده در روز جاری
            today_str = datetime.now().strftime('%Y-%m-%d')
            today_docs_count = len(df[df['تاریخ'].dt.strftime('%Y-%m-%d') == today_str])
            self.today_docs_label.setText(f"اسناد امروز\n{today_docs_count} سند")
        except FileNotFoundError:
             # مدیریت خطای پیدا نشدن فایل
             self.bank_balance_label.setText("فایل یافت نشد"); self.cash_balance_label.setText("فایل یافت نشد"); self.today_docs_label.setText("فایل یافت نشد")
        except Exception as e:
            # مدیریت خطاهای دیگر
            QMessageBox.critical(self, "خطای داشبورد", f"خطایی در بارگذاری داشبورد رخ داد:\n{e}")

    # تابع محاسبه مانده حساب‌ها
    def calculate_balances(self, df):
        accounts = {}
        for _, row in df.iterrows():
            debit_acc, credit_acc = str(row['کد بدهکار']), str(row['کد بستانکار'])
            amount = float(row['مبلغ'])
            # مقداردهی اولیه حساب‌ها در صورت عدم وجود
            accounts.setdefault(debit_acc, {'debit': 0, 'credit': 0})
            accounts.setdefault(credit_acc, {'debit': 0, 'credit': 0})
            # افزایش بدهکار و بستانکار
            accounts[debit_acc]['debit'] += amount
            accounts[credit_acc]['credit'] += amount
        # محاسبه مانده نهایی
        return {code: values['debit'] - values['credit'] for code, values in accounts.items()}

    # تابع رسم نمودار درآمد و هزینه
    def plot_income_expense(self, df):
        persian_font = get_persian_font() # دریافت فونت فارسی
        
        # گروه‌بندی درآمد و هزینه بر اساس ماه
        df['ماه'] = df['تاریخ'].dt.to_period('M')
        income = df[df['کد بستانکار'].astype(str).str.startswith('4')].groupby('ماه')['مبلغ'].sum()
        expense = df[df['کد بدهکار'].astype(str).str.startswith('5')].groupby('ماه')['مبلغ'].sum()
        plot_df = pd.DataFrame({'درآمد': income, 'هزینه': expense}).fillna(0)
        
        # پاک کردن نمودار قبلی و رسم نمودار جدید
        self.income_expense_chart.axes.clear()
        plot_df.plot(kind='bar', ax=self.income_expense_chart.axes)
        
        # تابع تبدیل تاریخ میلادی به ماه شمسی
        def gregorian_to_jalali_month(period):
            start_time = period.start_time
            j_date = jdatetime.date.fromgregorian(year=start_time.year, month=start_time.month, day=start_time.day)
            return j_date.strftime("%B %Y")

        # ایجاد لیبل‌های شمسی برای محور افقی
        jalali_labels = [gregorian_to_jalali_month(p) for p in plot_df.index]
        
        # آماده‌سازی متون فارسی برای نمایش در نمودار
        title = reshape('نمودار ماهانه درآمد و هزینه')
        xlabel = reshape('ماه')
        ylabel = reshape('مبلغ')
        legend_labels = [reshape(label) for label in plot_df.columns]
        x_tick_labels = [reshape(label) for label in jalali_labels]

        # تنظیم فونت فارسی برای بخش‌های مختلف نمودار
        if persian_font:
            self.income_expense_chart.axes.set_title(title, fontproperties=persian_font)
            self.income_expense_chart.axes.set_xlabel(xlabel, fontproperties=persian_font)
            self.income_expense_chart.axes.set_ylabel(ylabel, fontproperties=persian_font)
            self.income_expense_chart.axes.set_xticklabels(x_tick_labels, fontproperties=persian_font, rotation=45, ha='right')
            self.income_expense_chart.axes.legend(labels=legend_labels, prop=persian_font)
            for label in self.income_expense_chart.axes.get_yticklabels():
                label.set_fontproperties(persian_font)
        else:
            # حالت جایگزین در صورت نبود فونت فارسی
            self.income_expense_chart.axes.set_title('Monthly Income vs Expense')
            self.income_expense_chart.axes.set_xticklabels([p.strftime('%Y-%m') for p in plot_df.index], rotation=45, ha='right')

        # تنظیمات نهایی و نمایش نمودار
        self.income_expense_chart.figure.tight_layout()
        self.income_expense_chart.draw()

    # تابع باز کردن پنجره ثبت/ویرایش سند
    def open_transaction_window(self):
        # جلوگیری از باز شدن چند پنجره همزمان
        if self.transaction_window_instance is None or not self.transaction_window_instance.isVisible():
            self.transaction_window_instance = TransactionWindow()
        self.transaction_window_instance.show()
        self.transaction_window_instance.activateWindow()

    # تابع باز کردن پنجره گزارشات
    def open_reports_window(self):
        if self.reports_window_instance is None or not self.reports_window_instance.isVisible():
            self.reports_window_instance = ReportsWindow()
        self.reports_window_instance.show()
        self.reports_window_instance.activateWindow()

    # تابع باز کردن پنجره مدیریت سرفصل‌ها
    def open_accounts_window(self):
        if self.accounts_window_instance is None or not self.accounts_window_instance.isVisible():
            self.accounts_window_instance = AccountsWindow()
        self.accounts_window_instance.show()
        self.accounts_window_instance.activateWindow()

    # تابع تهیه نسخه پشتیبان
    def backup_data(self):
        source_file = "src/transactions.xlsx"
        try:
            # ایجاد نام پیش‌فرض برای فایل پشتیبان
            default_name = f"backup-{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.xlsx"
            # باز کردن دیالوگ ذخیره فایل
            path, _ = QFileDialog.getSaveFileName(self, "ذخیره فایل پشتیبان", default_name, "Excel Files (*.xlsx)")
            if path:
                # کپی کردن فایل
                shutil.copy(source_file, path)
                QMessageBox.information(self, "موفقیت", f"نسخه پشتیبان با موفقیت در مسیر زیر ذخیره شد:\n{path}")
        except FileNotFoundError:
            QMessageBox.warning(self, "خطا", "فایل تراکنش‌ها برای پشتیبان‌گیری یافت نشد.")
        except Exception as e:
            QMessageBox.critical(self, "خطا", f"خطایی در هنگام تهیه پشتیبان رخ داد:\n{e}")

    # تابع بازیابی اطلاعات
    def restore_data(self):
        # نمایش پیام هشدار قبل از بازیابی
        reply = QMessageBox.question(self, "تایید بازیابی", 
                                     "توجه: با این کار، تمام اطلاعات فعلی شما با اطلاعات فایل پشتیبان جایگزین خواهد شد. آیا ادامه می‌دهید؟",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No, QMessageBox.StandardButton.No)
        if reply == QMessageBox.StandardButton.Yes:
            destination_file = "src/transactions.xlsx"
            # باز کردن دیالوگ انتخاب فایل
            path, _ = QFileDialog.getOpenFileName(self, "انتخاب فایل پشتیبان", "", "Excel Files (*.xlsx)")
            if path:
                try:
                    # کپی کردن فایل پشتیبان روی فایل اصلی
                    shutil.copy(path, destination_file)
                    QMessageBox.information(self, "موفقیت", "اطلاعات با موفقیت بازیابی شد.")
                except Exception as e:
                    QMessageBox.critical(self, "خطا", f"خطایی در هنگام بازیابی اطلاعات رخ داد:\n{e}")

# نقطه شروع اجرای برنامه
if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setStyle('Fusion') # تنظیم استایل ظاهری
    dashboard = Dashboard()
    dashboard.show()
    sys.exit(app.exec())