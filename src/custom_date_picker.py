# src/custom_date_picker.py
from PyQt6.QtWidgets import (QDialog, QGridLayout, QPushButton, QLabel, QHBoxLayout,
                             QVBoxLayout, QWidget, QLineEdit, QSizePolicy, QSpinBox,
                             QDialogButtonBox)
from PyQt6.QtCore import Qt, QDateTime
import jdatetime
from datetime import datetime

# کلاس دیالوگ تقویم شمسی
class JalaliDateTimeDialog(QDialog):
    def __init__(self, initial_datetime=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("انتخاب تاریخ و ساعت")
        self.selected_jdatetime = None
        
        # تنظیم تاریخ اولیه (اگر مشخص نشده باشد، تاریخ فعلی)
        initial_jdatetime = jdatetime.datetime.now()
        if initial_datetime:
            initial_jdatetime = jdatetime.datetime.fromgregorian(datetime=initial_datetime)

        self.current_year = initial_jdatetime.year
        self.current_month = initial_jdatetime.month
        
        self.layout = QVBoxLayout(self)
        
        # بخش ناوبری (ماه قبل/بعد و نمایش ماه و سال)
        nav_layout = QHBoxLayout()
        self.prev_month_btn = QPushButton("<")
        self.next_month_btn = QPushButton(">")
        self.month_year_label = QLabel()
        
        nav_layout.addWidget(self.prev_month_btn)
        nav_layout.addStretch()
        nav_layout.addWidget(self.month_year_label)
        nav_layout.addStretch()
        nav_layout.addWidget(self.next_month_btn)
        
        self.prev_month_btn.clicked.connect(self.prev_month)
        self.next_month_btn.clicked.connect(self.next_month)
        self.layout.addLayout(nav_layout)
        
        # بخش گرید تقویم
        self.grid_layout = QGridLayout()
        self.grid_layout.setSpacing(5)
        
        # نمایش نام روزهای هفته
        weekdays = ["ش", "ی", "د", "س", "چ", "پ", "ج"]
        for i, day in enumerate(weekdays):
            self.grid_layout.addWidget(QLabel(day, alignment=Qt.AlignmentFlag.AlignCenter), 0, i)
        
        self.layout.addLayout(self.grid_layout)
        
        # بخش انتخاب زمان (ساعت و دقیقه)
        time_layout = QHBoxLayout()
        time_layout.addStretch()
        self.hour_spinbox = QSpinBox()
        self.hour_spinbox.setRange(0, 23)
        self.hour_spinbox.setValue(initial_jdatetime.hour)
        
        self.minute_spinbox = QSpinBox()
        self.minute_spinbox.setRange(0, 59)
        self.minute_spinbox.setValue(initial_jdatetime.minute)
        
        time_layout.addWidget(QLabel("ساعت:"))
        time_layout.addWidget(self.hour_spinbox)
        time_layout.addWidget(QLabel(":"))
        time_layout.addWidget(self.minute_spinbox)
        time_layout.setDirection(QHBoxLayout.Direction.RightToLeft)
        time_layout.addStretch()
        self.layout.addLayout(time_layout)
        
        # دکمه‌های تایید و لغو
        button_box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        button_box.accepted.connect(self.confirm_selection)
        button_box.rejected.connect(self.reject)
        self.layout.addWidget(button_box)

        self.day_buttons = {}
        self.selected_day = initial_jdatetime.day
        self.update_calendar()

    # تابع به‌روزرسانی و نمایش روزهای ماه در تقویم
    def update_calendar(self):
        # حذف دکمه‌های ماه قبلی
        for btn in self.day_buttons.values():
            btn.deleteLater()
        self.day_buttons.clear()
        
        self.month_year_label.setText(f"{jdatetime.date(self.current_year, self.current_month, 1).strftime('%B')} {self.current_year}")
        
        first_day_of_month = jdatetime.date(self.current_year, self.current_month, 1)
        start_weekday = (first_day_of_month.weekday() + 1) % 7 # روز شروع هفته
        
        # محاسبه تعداد روزهای ماه (با در نظر گرفتن سال کبیسه)
        days_in_month = 31
        if self.current_month > 6: days_in_month = 30
        if self.current_month == 12 and not jdatetime.date(self.current_year, 1, 1).isleap(): days_in_month = 29

        row = 1
        col = start_weekday
        
        # ایجاد دکمه برای هر روز
        for day in range(1, days_in_month + 1):
            btn = QPushButton(str(day))
            btn.setCheckable(True)
            if day == self.selected_day:
                btn.setChecked(True)
            btn.clicked.connect(lambda _, d=day: self.day_selected(d))
            self.grid_layout.addWidget(btn, row, col)
            self.day_buttons[day] = btn
            col += 1
            if col > 6:
                col = 0
                row += 1

    # رفتن به ماه قبل
    def prev_month(self):
        self.current_month -= 1
        if self.current_month < 1:
            self.current_month = 12
            self.current_year -= 1
        self.update_calendar()

    # رفتن به ماه بعد
    def next_month(self):
        self.current_month += 1
        if self.current_month > 12:
            self.current_month = 1
            self.current_year += 1
        self.update_calendar()
        
    # تابع انتخاب یک روز
    def day_selected(self, day):
        # لغو انتخاب روز قبلی
        if self.selected_day is not None and self.selected_day in self.day_buttons:
            self.day_buttons[self.selected_day].setChecked(False)
        self.selected_day = day
        self.day_buttons[day].setChecked(True)

    # تابع تایید نهایی انتخاب
    def confirm_selection(self):
        if self.selected_day is not None:
            hour = self.hour_spinbox.value()
            minute = self.minute_spinbox.value()
            # ساخت شیء jdatetime با تاریخ و زمان انتخاب شده
            self.selected_jdatetime = jdatetime.datetime(
                self.current_year, self.current_month, self.selected_day,
                hour, minute
            )
            self.accept()
        else:
            self.reject()

# کلاس ویجت انتخاب‌گر تاریخ شمسی (که از دیالوگ بالا استفاده می‌کند)
class ShamsiDatePicker(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.gregorian_datetime = None # نگهداری تاریخ به صورت میلادی

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.line_edit = QLineEdit()
        self.line_edit.setReadOnly(True) # فقط قابل خواندن
        
        self.button = QPushButton("📅") # دکمه باز کردن تقویم
        self.button.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Expanding)
        
        layout.addWidget(self.line_edit)
        layout.addWidget(self.button)
        
        self.button.clicked.connect(self.open_calendar)
        self.setDateTime(datetime.now()) # تنظیم تاریخ اولیه

    # تابع باز کردن دیالوگ تقویم
    def open_calendar(self):
        dialog = JalaliDateTimeDialog(self.gregorian_datetime, self)
        if dialog.exec():
            jalali_dt = dialog.selected_jdatetime
            if jalali_dt:
                # تبدیل تاریخ شمسی انتخاب شده به میلادی و تنظیم آن
                self.setDateTime(jalali_dt.togregorian())

    # تابع تنظیم تاریخ (ورودی میلادی)
    def setDateTime(self, gregorian_datetime):
        self.gregorian_datetime = gregorian_datetime
        # تبدیل میلادی به شمسی برای نمایش
        j_dt = jdatetime.datetime.fromgregorian(datetime=gregorian_datetime)
        self.line_edit.setText(j_dt.strftime("%Y/%m/%d %H:%M"))
    
    # تابع دریافت تاریخ (خروجی میلادی)
    def getDateTime(self):
        return self.gregorian_datetime