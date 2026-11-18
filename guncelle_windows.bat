@echo off
cd /d "%~dp0"
git pull
call venv\Scripts\activate.bat
pip install flask customtkinter
echo.
echo Guncelleme tamamlandi! Simdi baslat_windows.vbs dosyasina cift tiklayabilirsiniz.
pause
