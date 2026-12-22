from datetime import datetime
from typing import Optional
from utils.i18n import is_rtl

try:
    import jdatetime
except ImportError:
    jdatetime = None

PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")


def to_persian_digits(text: str) -> str:
    return str(text).translate(PERSIAN_DIGITS)


def format_jalali(dt: Optional[datetime], with_time: bool = False) -> str:
    if not dt:
        return "—"
    if jdatetime and is_rtl():
        jdt = jdatetime.datetime.fromgregorian(datetime=dt)
        fmt = "%Y/%m/%d - %H:%M" if with_time else "%Y/%m/%d"
        return to_persian_digits(jdt.strftime(fmt))
    fmt = "%Y-%m-%d %H:%M" if with_time else "%Y-%m-%d"
    return dt.strftime(fmt)


def today_jalali_full() -> str:
    now = datetime.now()
    if jdatetime and is_rtl():
        jdt = jdatetime.datetime.fromgregorian(datetime=now)
        weekdays = ["شنبه", "یکشنبه", "دوشنبه", "سه‌شنبه", "چهارشنبه", "پنجشنبه", "جمعه"]
        months = [
            "فروردین", "اردیبهشت", "خرداد", "تیر", "مرداد", "شهریور",
            "مهر", "آبان", "آذر", "دی", "بهمن", "اسفند",
        ]
        wd = weekdays[jdt.weekday()]
        m = months[jdt.month - 1]
        return to_persian_digits(f"{wd}، {jdt.day} {m} {jdt.year}")
    return now.strftime("%A, %d %B %Y")
