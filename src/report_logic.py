# src/report_logic.py
import pandas as pd

# تابع داخلی برای محاسبه مانده حساب‌ها (مشترک بین گزارش‌ها)
def _calculate_account_balances(df):
    """یک تابع داخلی برای محاسبه مانده حساب‌ها"""
    accounts = {}
    for _, row in df.iterrows():
        debit_acc, credit_acc = str(row['کد بدهکار']), str(row['کد بستانکار'])
        amount = float(row['مبلغ'])
        # مقداردهی اولیه در صورت عدم وجود حساب
        accounts.setdefault(debit_acc, {'debit': 0, 'credit': 0})
        accounts.setdefault(credit_acc, {'debit': 0, 'credit': 0})
        # افزایش گردش بدهکار و بستانکار
        accounts[debit_acc]['debit'] += amount
        accounts[credit_acc]['credit'] += amount
    
    # محاسبه مانده نهایی هر حساب
    balances = {code: values['debit'] - values['credit'] for code, values in accounts.items()}
    return accounts, balances

# تابع محاسبه تراز آزمایشی ۴ ستونی
def calculate_trial_balance(df):
    """محاسبه داده‌های تراز آزمایشی ۴ ستونی"""
    accounts, _ = _calculate_account_balances(df)
    report_data = []
    
    # متغیرها برای نگهداری جمع کل ستون‌ها
    total_debit_turnover, total_credit_turnover = 0, 0
    total_debit_balance, total_credit_balance = 0, 0

    # حلقه بر روی حساب‌ها برای محاسبه گردش و مانده هر حساب
    for acc_code, values in sorted(accounts.items()):
        debit_turnover, credit_turnover = values['debit'], values['credit']
        balance = debit_turnover - credit_turnover
        debit_balance = balance if balance > 0 else 0
        credit_balance = -balance if balance < 0 else 0
        
        report_data.append({
            "کد حساب": acc_code,
            "گردش بدهکار": debit_turnover,
            "گردش بستانکار": credit_turnover,
            "مانده بدهکار": debit_balance,
            "مانده بستانکار": credit_balance,
        })

        # افزودن مقادیر به جمع کل
        total_debit_turnover += debit_turnover
        total_credit_turnover += credit_turnover
        total_debit_balance += debit_balance
        total_credit_balance += credit_balance

    # ایجاد دیکشنری برای سطر جمع کل
    totals = {
        "کد حساب": "جمع کل",
        "گردش بدهکار": total_debit_turnover,
        "گردش بستانکار": total_credit_turnover,
        "مانده بدهکار": total_debit_balance,
        "مانده بستانکار": total_credit_balance,
    }
    
    return report_data, totals

# تابع محاسبه صورت سود و زیان
def calculate_income_statement(df):
    """محاسبه داده‌های صورت سود و زیان"""
    _, balances = _calculate_account_balances(df)
    
    income_items, expense_items = [], []
    total_income, total_expense = 0, 0

    # تفکیک حساب‌های درآمد و هزینه
    for acc_code, balance in balances.items():
        if str(acc_code).startswith('4'):  # حساب‌های درآمد
            income = -balance # مانده بستانکار درآمدها مثبت در نظر گرفته می‌شود
            total_income += income
            income_items.append({"شرح": f"   {acc_code}", "مبلغ": income})
        elif str(acc_code).startswith('5'):  # حساب‌های هزینه
            expense = balance # مانده بدهکار هزینه‌ها مثبت است
            total_expense += expense
            expense_items.append({"شرح": f"   {acc_code}", "مبلغ": expense})

    # محاسبه سود خالص
    net_profit = total_income - total_expense
    
    return income_items, total_income, expense_items, total_expense, net_profit

# تابع محاسبه ترازنامه
def calculate_balance_sheet(full_df, end_date):
    """محاسبه داده‌های ترازنامه"""
    # فیلتر کردن تراکنش‌ها تا تاریخ مشخص شده
    historical_df = full_df[full_df['تاریخ'] <= end_date]
    _, balances = _calculate_account_balances(historical_df)
    
    assets, liabilities, equity = [], [], []
    total_assets, total_liabilities, total_equity = 0, 0, 0
    
    # تفکیک دارایی‌ها، بدهی‌ها و حقوق صاحبان سهام
    for code, balance in balances.items():
        code_str = str(code)
        if code_str.startswith('1'): # دارایی‌ها
            assets.append({"شرح": code_str, "مبلغ": balance})
            total_assets += balance
        elif code_str.startswith('2'): # بدهی‌ها
            liabilities.append({"شرح": code_str, "مبلغ": -balance})
            total_liabilities -= balance
        elif code_str.startswith('3'): # حقوق صاحبان سهام
            equity.append({"شرح": code_str, "مبلغ": -balance})
            total_equity -= balance
            
    # محاسبه سود (زیان) انباشته سال جاری
    # این بخش برای تراز شدن ترازنامه ضروری است
    income_statement_df = historical_df[historical_df['تاریخ'].dt.year == end_date.year]
    _, temp_balances = _calculate_account_balances(income_statement_df)
    retained_earnings = 0
    for code, balance in temp_balances.items():
        if str(code).startswith('4'): retained_earnings -= balance  # درآمدها
        if str(code).startswith('5'): retained_earnings -= balance  # هزینه‌ها (از آنجا که هزینه‌ها بدهکار هستند، با کم کردن، به سود اضافه می‌شوند)
            
    if retained_earnings != 0:
        equity.append({"شرح": "سود (زیان) انباشته", "مبلغ": retained_earnings})
        total_equity += retained_earnings
        
    # محاسبه جمع بدهی‌ها و حقوق صاحبان سهام
    total_liabilities_and_equity = total_liabilities + total_equity
    
    return assets, total_assets, liabilities, equity, total_liabilities_and_equity