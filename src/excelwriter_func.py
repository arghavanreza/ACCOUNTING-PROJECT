# src/excelwriter_func.py
# وارد کردن کتابخانه‌های مورد نیاز
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
import os

# تابع اضافه کردن یک سطر به فایل اکسل
def append_row_to_excel(file_path, *args):
    """
    هر آرگومان را در سلول‌های یک سطر جدید در فایل اکسل وارد می‌کند.
    - file_path: مسیر فایل اکسل
    - *args: مقادیر مورد نظر برای ورود به سطر جدید
    """
    # بررسی وجود فایل
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"فایل پیدا نشد: {file_path}")

    # بارگذاری فایل اکسل
    wb = load_workbook(file_path)
    sheet = wb.active # انتخاب شیت فعال

    # پیدا کردن شماره سطر بعدی
    next_row = sheet.max_row + 1
    # نوشتن مقادیر در ستون‌های سطر جدید
    for col_index, value in enumerate(args, start=1):
        col_letter = get_column_letter(col_index) # تبدیل شماره ستون به حرف (e.g., 1 -> A)
        sheet[f"{col_letter}{next_row}"] = value

    # ذخیره تغییرات
    wb.save(file_path)