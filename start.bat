@echo off
start cmd /k "cd /d "C:\Users\dehbi\OneDrive\Bureau\PFE M2\backend" && python run.py"
start cmd /k "cd /d "C:\Users\dehbi\OneDrive\Bureau\PFE M2\backend\app" && python PipelineComplet.py"
timeout /t 5 /nobreak
start "" "http://localhost:5000"