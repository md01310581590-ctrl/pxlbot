@echo off
chcp 65001 >nul
cd /d "%~dp0"
python -c "import zipfile; files=['main.py','config.py','handlers.py','keyboards.py','states.py','smeta_generator.py','requirements.txt','Dockerfile','.env']; z=zipfile.ZipFile(r'..\pxlbot_bothost_deploy.zip','w',zipfile.ZIP_DEFLATED); [z.write(f,f) for f in files]; z.close()"
echo ===============================================================
echo Готовый архив pxlbot_bothost_deploy.zip создан на Рабочем столе!
echo Теперь загрузите его на сайт Bothost.ru
echo ===============================================================
pause
