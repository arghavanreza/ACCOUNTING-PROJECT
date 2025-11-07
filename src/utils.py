# src/utils.py
import os
import time
from datetime import datetime
import matplotlib.font_manager as fm
import arabic_reshaper
from bidi.algorithm import get_display
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

# --- بخش فونت و آماده‌سازی متن ---
def get_persian_font():
    """پیدا کردن یک فونت فارسی مناسب در سیستم"""
    # جستجو در میان فونت‌های نصب شده
    for font in fm.findSystemFonts(fontpaths=None, fontext='ttf'):
        try:
            # بررسی وجود نام‌های رایج فونت‌های فارسی
            if any(name in font.lower() for name in ['vazir', 'tahoma', 'arial', 'b nazanin', 'sahel']):
                return fm.FontProperties(fname=font)
        except RuntimeError:
            continue
    return None # در صورت پیدا نشدن، None برمی‌گرداند

def reshape(text):
    """آماده‌سازی متن فارسی برای نمایش صحیح در نمودارهای Matplotlib"""
    # ابتدا متن را reshape کرده و سپس جهت آن را برای نمایش درست تنظیم می‌کند
    return get_display(arabic_reshaper.reshape(text))

# --- بخش توابع زمانی ---
def generate_transaction_code():
    """تولید کد یکتای تراکنش بر اساس زمان (یونیکس تایم‌استمپ)"""
    timestamp = int(time.time())
    return f"TS{timestamp}"

def convert_timestamp_to_datetime(timestamp):
    """تبدیل تایم‌استمپ به رشته تاریخ خوانا"""
    dt = datetime.fromtimestamp(int(timestamp))
    return dt.strftime('%Y-%m-%d %H:%M:%S')

# --- بخش تابع نوشتن در اکسل ---
def append_row_to_excel(file_path, *args):
    """
    هر آرگومان را در سلول‌های یک سطر جدید در فایل اکسل وارد می‌کند.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"فایل پیدا نشد: {file_path}")

    wb = load_workbook(file_path)
    sheet = wb.active

    next_row = sheet.max_row + 1
    for col_index, value in enumerate(args, start=1):
        col_letter = get_column_letter(col_index)
        sheet[f"{col_letter}{next_row}"] = value

    wb.save(file_path)