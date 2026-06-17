@echo off
title SmartMail Uni - Lancement complet
echo ============================================
echo   Lancement de SmartMail Uni
echo ============================================
echo.

REM --- 1. Demarrer le backend Flask ---
echo [1/3] Demarrage du backend Flask...
start /min "Backend Flask" cmd /k "cd /d "C:\Users\dehbi\OneDrive\Bureau\PFE M2\backend" && python run.py"

REM --- 2. Demarrer le pipeline de classification (gere Ollama lui-meme) ---
echo [2/3] Demarrage du pipeline de classification...
start /min "Pipeline Classification" cmd /k "cd /d "C:\Users\dehbi\OneDrive\Bureau\PFE M2\backend\app" && python PipelineComplet.py"

REM --- 3. Demarrer le frontend React ---
echo [3/3] Demarrage du frontend React...
start /min "Frontend React" cmd /k "cd /d "C:\Users\dehbi\OneDrive\Bureau\PFE M2\frontend" && npm start"

echo.
echo Tous les composants sont en cours de lancement (fenetres minimisees).
echo.
pause