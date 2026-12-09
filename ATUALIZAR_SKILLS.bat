@echo off
cd /d "%~dp0"
python ".agents\skills\social-mkt\scripts\sync_skills.py"
echo.
echo Pronto! Se quiser verificar dependencias do Vidiola:
python ".agents\skills\vidiola\scripts\doctor.py"
pause
