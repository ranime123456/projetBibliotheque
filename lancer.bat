@echo off
title BookMind
echo ========================================
echo          BookMind
echo   Bibliotheque Intelligente
echo ========================================
echo.

if "%GEMINI_API_KEY%"=="" (
    echo La cle Gemini n'est pas definie.
    echo Obtenez une cle GRATUITE sur :
    echo https://aistudio.google.com/app/apikey
    echo.
    set /p GEMINI_API_KEY="Collez votre cle Gemini ici : "
    echo.
)

echo Lancement de BookMind...
echo.
python app.py

if errorlevel 1 (
    echo.
    echo ERREUR. Verifiez que Python est installe :
    echo https://python.org
    pause
)
