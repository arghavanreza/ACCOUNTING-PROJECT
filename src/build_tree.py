# src/build_tree.py
import os
import pandas as pd
from PyQt6.QtWidgets import QTreeWidgetItem
from PyQt6.QtGui import QIcon

# تابع اصلی برای ساخت آیتم‌های درختی
def build_account_tree_items(excel_path: str, hide_code: bool = False) -> list:
    try:
        # خواندن فایل اکسل
        df = pd.read_excel(excel_path)
    except FileNotFoundError:
        return [] # در صورت عدم وجود فایل، لیست خالی برگردان

    items = {} # دیکشنری برای نگهداری آیتم‌های درختی با کلید کد حساب
    # اطمینان از اینکه کدها به صورت رشته با 6 رقم (با صفرهای ابتدایی) خوانده می‌شوند
    df['کد حساب'] = df['کد حساب'].astype(str).str.zfill(6)
    df = df.sort_values(by='کد حساب') # مرتب‌سازی بر اساس کد

    # حلقه بر روی ردیف‌های دیتافریم
    for index, row in df.iterrows():
        code = row['کد حساب']
        name = row['نام حساب']
        
        # تعیین نام نمایشی (با یا بدون کد)
        display_name = f"{code} - {name}" if not hide_code else name
        tree_item = QTreeWidgetItem([display_name])

        # آیکون‌گذاری بر اساس سطح حساب
        # کدهای گروه: X00000, کدهای کل: XXX000, کدهای معین: XXXXXX
        is_group = code.endswith('00000')
        is_control = code.endswith('000') and not is_group
        is_detail = not is_group and not is_control
        
        icon_path = ""
        # آیکون فولدر برای گروه‌ها و حساب‌های کل
        if is_group or is_control:
            icon_path = os.path.join('src/icons', f"{code[0]}.png")
        # آیکون فایل برای حساب‌های سطح آخر (معین)
        elif is_detail:
            icon_path = os.path.join('src/icons', f"icon{code[0]}.png")

        # تنظیم آیکون در صورت وجود فایل آن
        if icon_path and os.path.isfile(icon_path):
            tree_item.setIcon(0, QIcon(icon_path))
        
        items[code] = tree_item

        # پیدا کردن والد بر اساس ساختار کدینگ 6 رقمی
        parent_code = None
        if is_detail: # حساب معین
            parent_code = code[:3] + '000' # والد آن حساب کل است
        elif is_control: # حساب کل
            parent_code = code[0] + '00000' # والد آن حساب گروه است
        
        # افزودن آیتم به والد خود در صورت وجود والد
        if parent_code in items:
            items[parent_code].addChild(tree_item)
    
    # فقط آیتم‌های سطح بالا (گروه‌ها) را برگردان
    return [item for code, item in items.items() if code.endswith('00000')]