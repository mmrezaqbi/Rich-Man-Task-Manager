<div align="center">

# 💎 Rich Man Task Manager

<p dir="rtl"><b>مدیریت تسک و برنامه‌ریزی دسکتاپ، دوزبانه و با ظاهر Liquid Glass</b></p>
<p>A bilingual (Persian / English) desktop task manager with a liquid glass interface</p>

<img alt="Python 3.10+" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white">
<img alt="PySide6" src="https://img.shields.io/badge/UI-PySide6-41CD52?style=for-the-badge&logo=qt&logoColor=white">
<img alt="SQLite" src="https://img.shields.io/badge/DB-SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white">
<a href="LICENSE"><img alt="MIT License" src="https://img.shields.io/badge/License-MIT-8B5CF6?style=for-the-badge"></a>

<br><br>

<a href="#fa"><kbd> <br> 🇮🇷 فارسی <br> </kbd></a>&nbsp;&nbsp;
<a href="#en"><kbd> <br> 🇬🇧 English <br> </kbd></a>

<br><br>

<img src="docs/fa.png" alt="داشبورد فارسی" width="90%">

</div>

<br>

<a id="fa"></a>
<div dir="rtl">

## ✨ امکانات

<table>
<tr>
<td width="50%" valign="top"><h3>✅ تسک‌ها</h3>دسته‌بندی، پروژه، اولویت، وضعیت، سررسید و تگ، همراه با جستجو و فیلتر سریع</td>
<td width="50%" valign="top"><h3>📊 داشبورد</h3>آمار کلی، نمودار سه‌بعدی، حلقه‌ی پیشرفت و برنامه‌ی امروز</td>
</tr>
<tr>
<td valign="top"><h3>⏰ یادآور</h3>اعلان با تکرار دلخواه و سکوت در ساعت ۲۳ تا ۷</td>
<td valign="top"><h3>🍅 پومودورو</h3>تایمر تمرکز ۲۵ دقیقه‌ای با اعلان پایان</td>
</tr>
<tr>
<td valign="top"><h3>📁 گزارش و پشتیبان</h3>خروجی PDF، Excel و CSV، بکاپ و بازیابی دیتابیس، سطل زباله</td>
<td valign="top"><h3>🌐 ظاهر و زبان</h3>فارسی راست‌چین با تاریخ شمسی، انگلیسی چپ‌چین، تم شیشه‌ای تیره و روشن</td>
</tr>
</table>

تقویم و فهرست پروژه‌ها و اهداف هم در برنامه موجود است.

## 🚀 نصب و اجرا

به Python نسخه‌ی ۳٫۱۰ یا بالاتر نیاز دارید.

</div>

```bash
git clone https://github.com/mmrezaqbi/Rich-Man-Task-Manager.git
cd Rich-Man-Task-Manager
pip install -r requirements.txt
python main.py
```

<div dir="rtl">

برای ساخت فایل اجرایی ویندوز، <code>build.bat</code> را اجرا کنید. خروجی در پوشه‌ی <code>dist</code> قرار می‌گیرد.

<details>
<summary><b>💾 محل ذخیره‌ی داده‌ها</b></summary>
<br>

دیتابیس، بکاپ‌ها و فایل لاگ در ویندوز داخل <code>%APPDATA%\TaskManagerPro</code> و در لینوکس و مک داخل <code>~/.taskmanagerpro</code> ذخیره می‌شوند.
</details>

<details>
<summary><b>📝 نکته درباره‌ی PDF فارسی</b></summary>
<br>

فونت خروجی PDF از فونت‌های ویندوز (Tahoma یا Arial) خوانده می‌شود. روی سیستم‌عامل‌های دیگر متن فارسی درست نمایش داده نمی‌شود.
</details>

</div>

<hr>

<a id="en"></a>

## 🇬🇧 English

<div align="center"><img src="docs/en.png" alt="English dashboard" width="90%"></div>

- **Tasks:** categories, projects, priorities, statuses, due dates, tags, search and quick filters.
- **Focus:** repeating reminders (quiet from 23:00 to 07:00) and a 25-minute Pomodoro timer.
- **Data:** PDF, Excel and CSV export, database backup and restore, and a trash bin.
- **Interface:** switch language in Settings. Persian is right-to-left, English is left-to-right.

Install and run with the commands above. Python 3.10 or newer is required.

## 🗂️ Project structure

```text
├── main.py          # entry point
├── config.py        # paths and logging
├── database/        # SQLAlchemy models and backup
├── services/        # tasks, reminders, reports
├── ui/              # windows, effects, theme
├── utils/           # translations and dates
└── docs/            # screenshots
```

<div align="center">
<br>
<sub>Released under the <a href="LICENSE">MIT License</a></sub>
</div>
