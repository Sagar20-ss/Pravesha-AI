@echo off
REM Set Python 3.9 temporarily for this session
set PATH=C:\Users\user\AppData\Local\Programs\Python\Python39\;C:\Users\user\AppData\Local\Programs\Python\Python39\Scripts\;%PATH%
cd /d "C:\Users\user\Downloads\BMS_prj-master\pravesha_ai"
call venv\Scripts\Activate.bat
python app.py
pause
