@echo off
echo Installing dependencies...
pip install -r requirements.txt
echo Building Windows EXE...
pyinstaller --noconfirm --onefile --windowed --name "TaskManagerPro" main.py
echo Done! Your EXE is inside the dist\ folder.
pause
