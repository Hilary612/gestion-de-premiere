@echo off
setlocal
set "APP_URL=http://127.0.0.1:8000/"
cd /d "%~dp0"

curl.exe --silent --output NUL "%APP_URL%"
if errorlevel 1 (
    start "Gestion Primaire - serveur" /MIN /D "%~dp0" py manage.py runserver --noreload 127.0.0.1:8000
    for /L %%i in (1,1,60) do (
        ping 127.0.0.1 -n 1 -w 200 >nul
        curl.exe --silent --output NUL "%APP_URL%"
        if not errorlevel 1 goto open_app
    )
    echo Le serveur n'a pas demarre. Verifiez Python, les dependances et la base locale.
    pause
    exit /b 1
)

:open_app
set "EDGE=%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"
if not exist "%EDGE%" set "EDGE=%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"
if exist "%EDGE%" (
    start "" "%EDGE%" --app="%APP_URL%" --window-size=1280,800 --class=GestionPrimaire
) else (
    start "" "%APP_URL%"
)
endlocal
