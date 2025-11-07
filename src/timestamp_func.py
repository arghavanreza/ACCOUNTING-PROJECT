# src/timestamp_func.py
import time
from datetime import datetime

def generate_transaction_code():
    """تولید کد یکتای تراکنش بر اساس زمان (یونیکس تایم‌استمپ)"""
    timestamp = int(time.time()) # دریافت تایم‌استمپ فعلی
    return f"TS{timestamp}" # افزودن پیشوند TS

def convert_timestamp_to_datetime(timestamp):
    """تبدیل تایم‌استمپ به رشته تاریخ خوانا"""
    dt = datetime.fromtimestamp(int(timestamp)) # تبدیل تایم‌استمپ به شیء datetime
    return dt.strftime('%Y-%m-%d %H:%M:%S') # فرمت‌دهی به صورت رشته