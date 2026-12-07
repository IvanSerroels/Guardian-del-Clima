@echo off
REM ==================================================================
REM  Abrir GuardianClima.bat - Centro de control de GuardianClima ITBA
REM  Doble clic para usarlo: abre la app, genera el Excel, arma el zip
REM  de entrega (sin las claves), instala librerias y configura el .env.
REM  Usa la misma paleta "Glaciar" que la aplicacion (colores ANSI).
REM ==================================================================
setlocal
title GuardianClima ITBA - Centro de control
chcp 65001 >nul
cd /d "%~dp0"

REM --- Colores (secuencias ANSI, Windows 10/11) ---
for /F %%a in ('echo prompt $E ^| cmd') do set "ESC=%%a"
set "CEL=%ESC%[1;38;2;56;189;248m"
set "AGU=%ESC%[38;2;165;243;252m"
set "BLA=%ESC%[1;38;2;240;249;255m"
set "TUR=%ESC%[1;38;2;94;234;212m"
set "CRE=%ESC%[1;38;2;253;230;138m"
set "ROS=%ESC%[1;38;2;253;164;175m"
set "GRI=%ESC%[38;2;148;163;184m"
set "LIN=%ESC%[38;2;30;90;128m"
set "BAR=%ESC%[1;97;48;2;12;74;110m"
set "TEC=%ESC%[1;38;2;8;47;73;48;2;56;189;248m"
set "RST=%ESC%[0m"
set "RAYA=%LIN%  ------------------------------------------------------------------------------%RST%"

REM --- Si no estan los archivos de la app, casi seguro se abrio desde el zip ---
if not exist "main.py" goto sin_proyecto

call :buscar_python
if not defined PY goto sin_python

:menu
cls
call :estado
echo.
echo %BAR%  * GUARDIANCLIMA  -  ITBA                                    Centro de control  %RST%
echo.
%PY% -c "import consola; [consola.consola.print(f) for f in consola._logo()]" 2>nul
echo.
echo                       %CEL%I T B A%RST%   %GRI%clima, historial, estadisticas e IA%RST%
echo.
echo %RAYA%
echo   %GRI%Python ........%RST% %PYVER%
echo   %GRI%Librerias .....%RST% %LIBS%
echo   %GRI%Claves (.env) .%RST% %CLAVES%
echo %RAYA%
echo.
echo     %TEC% 1 %RST%  %BLA%Abrir la aplicacion%RST%              %GRI%Menu de acceso y menu principal%RST%
echo     %TEC% 2 %RST%  %BLA%Generar el Excel%RST%                 %GRI%Los 3 graficos del historial%RST%
echo     %TEC% 3 %RST%  %BLA%Preparar el zip de entrega%RST%       %GRI%Todo el proyecto SIN las claves%RST%
echo     %TEC% 4 %RST%  %BLA%Abrir la carpeta del proyecto%RST%    %GRI%Donde estan los CSV y el Excel%RST%
echo     %TEC% 5 %RST%  %BLA%Instalar / actualizar librerias%RST%  %GRI%requests, dotenv, rich, openpyxl%RST%
echo     %TEC% 6 %RST%  %BLA%Leer el README%RST%                   %GRI%Instrucciones completas%RST%
echo     %TEC% 7 %RST%  %BLA%Configurar las claves (.env)%RST%     %GRI%API keys de OpenWeatherMap y Gemini%RST%
echo.
echo     %TEC% 0 %RST%  %BLA%Salir%RST%
echo.
echo %RAYA%
echo.
choice /c 12345670 /n /m "  > Elegi una opcion: "
if errorlevel 8 goto salir
if errorlevel 7 goto claves
if errorlevel 6 goto readme
if errorlevel 5 goto instalar
if errorlevel 4 goto carpeta
if errorlevel 3 goto entrega
if errorlevel 2 goto excel
if errorlevel 1 goto app
goto menu

:app
call :requiere_librerias || goto menu
if not exist ".env" (
    cls
    call :encabezado "Abrir la aplicacion"
    echo   %CRE%[ ! ]%RST% No existe el archivo .env con las API keys.
    echo         Sin claves la app abre, pero no puede consultar el clima ni la IA.
    echo.
    choice /c SN /n /m "  > Crearlo ahora y abrirlo en el Bloc de notas? (S/N): "
    if not errorlevel 2 call :crear_env
)
cls
%PY% -W ignore main.py
echo.
echo %BAR%  * GUARDIANCLIMA  -  ITBA                              La aplicacion se cerro  %RST%
echo.
echo   %GRI%Presiona una tecla para volver al centro de control.%RST%
pause >nul
goto menu

:excel
call :requiere_librerias || goto menu
cls
call :encabezado "Generar el Excel con los 3 graficos"
echo   %GRI%Fuente: historial_global.csv%RST%
echo.
%PY% -W ignore generar_excel_graficos.py
echo.
echo   %GRI%Presiona una tecla para volver.%RST%
pause >nul
goto menu

:entrega
cls
call :encabezado "Preparar el zip de entrega"
echo   %GRI%Arma GuardianClima_entrega.zip con todo el proyecto EXCEPTO el .env%RST%
echo   %GRI%(tus claves reales) y verifica que ninguna clave quede en otro archivo.%RST%
echo.
%PY% -W ignore preparar_entrega.py
if errorlevel 1 (
    echo.
    echo   %ROS%[ X ] No se pudo armar el zip. Lee el mensaje de arriba.%RST%
) else (
    echo.
    echo   %TUR%[ OK ]%RST% El zip queda en la carpeta de arriba del proyecto. Se abre esa carpeta.
    echo   %CRE%[ ! ]%RST% Subi ESE zip. No comprimas la carpeta a mano: incluiria el .env.
    start "" explorer "%~dp0.."
)
echo.
echo   %GRI%Presiona una tecla para volver.%RST%
pause >nul
goto menu

:carpeta
start "" explorer "%~dp0"
goto menu

:instalar
cls
call :encabezado "Instalar / actualizar librerias"
echo   %GRI%requests, python-dotenv, rich y openpyxl%RST%
echo.
%PY% -m pip install --upgrade -r requirements.txt
if errorlevel 1 (
    echo.
    echo   %ROS%[ X ] No se pudieron instalar. Revisa tu conexion a internet.%RST%
) else (
    echo.
    echo   %TUR%[ OK ]%RST% Librerias instaladas.
)
echo.
echo   %GRI%Presiona una tecla para volver.%RST%
pause >nul
goto menu

:readme
start "" notepad "%~dp0README.md"
goto menu

:claves
call :crear_env
goto menu

:sin_proyecto
cls
echo.
echo %BAR%  * GUARDIANCLIMA  -  ITBA                                    Centro de control  %RST%
echo.
echo   %ROS%[ X ] No se encuentran los archivos de la aplicacion (main.py).%RST%
echo.
echo   Seguramente abriste este .bat desde ADENTRO del zip. Windows solo
echo   copia el .bat a una carpeta temporal, sin el resto de la app.
echo.
echo   %CEL%Para usarla:%RST%
echo     1. Cerra esta ventana.
echo     2. Clic derecho sobre el zip  ^>  "Extraer todo..."  ^>  Extraer.
echo     3. Entra a la carpeta extraida y abri este .bat desde ahi.
echo     4. Elegi la opcion 7 para cargar tus claves en el .env.
echo.
echo   %GRI%(Carpeta actual: %~dp0)%RST%
echo.
pause
exit /b 1

:sin_python
cls
echo.
echo %BAR%  * GUARDIANCLIMA  -  ITBA                                    Centro de control  %RST%
echo.
echo   %ROS%[ X ] No se encontro Python en esta computadora.%RST%
echo.
echo   Instalalo desde %AGU%https://www.python.org/downloads/%RST%
echo   y marca la opcion "Add Python to PATH" durante la instalacion.
echo.
pause
exit /b 1

:salir
cls
echo.
echo %BAR%  * GUARDIANCLIMA  -  ITBA                         Gracias por usar GuardianClima  %RST%
echo.
endlocal
exit /b 0

REM ------------------------------------------------------------------
REM  Subrutinas
REM ------------------------------------------------------------------
:encabezado
echo.
echo %BAR%  * GUARDIANCLIMA  -  ITBA                                    Centro de control  %RST%
echo.
echo   %CEL%* %~1%RST%
echo %RAYA%
echo.
exit /b 0

:buscar_python
set "PY="
py -3.14 --version >nul 2>&1
if not errorlevel 1 set "PY=py -3.14"
if not defined PY (
    py -3 --version >nul 2>&1
    if not errorlevel 1 set "PY=py -3"
)
if not defined PY (
    python --version >nul 2>&1
    if not errorlevel 1 set "PY=python"
)
exit /b 0

:estado
for /f "tokens=2" %%v in ('%PY% --version 2^>^&1') do set "PYVER=%TUR%%%v%RST%"
%PY% -c "import requests, dotenv, openpyxl, rich" >nul 2>&1
if errorlevel 1 (set "LIBS=%CRE%FALTAN - usa la opcion 5%RST%") else (set "LIBS=%TUR%OK%RST%")
if exist ".env" (set "CLAVES=%TUR%OK%RST%") else (set "CLAVES=%CRE%FALTA - usa la opcion 7%RST%")
exit /b 0

:crear_env
if not exist ".env" (
    if exist ".env.example" (copy /y ".env.example" ".env" >nul) else (type nul > ".env")
)
cls
call :encabezado "Configurar las claves (.env)"
echo   Se abre el archivo .env en el Bloc de notas.
echo   Pega cada clave despues del "=" (sin espacios ni comillas),
echo   guarda con Ctrl+S y cerra el Bloc de notas para continuar.
echo.
echo   %GRI%OpenWeatherMap: https://openweathermap.org/  (perfil ^> API keys)%RST%
echo   %GRI%Gemini:         https://aistudio.google.com/  (Get API key)%RST%
echo.
start "" /wait notepad "%~dp0.env"
exit /b 0

:requiere_librerias
%PY% -c "import requests, dotenv, openpyxl, rich" >nul 2>&1
if not errorlevel 1 exit /b 0
cls
call :encabezado "Instalando librerias"
echo   %CRE%[ ! ]%RST% Faltan librerias. Instalando por unica vez...
echo.
%PY% -m pip install -r requirements.txt
if errorlevel 1 (
    echo.
    echo   %ROS%[ X ] No se pudieron instalar. Revisa tu conexion a internet.%RST%
    pause >nul
    exit /b 1
)
exit /b 0