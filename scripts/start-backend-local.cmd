@echo off
set "PYTHONPATH=C:\Users\Akarshit Gupta\Documents\New project\backend"
cd /d "C:\Users\Akarshit Gupta\Documents\New project\backend"
"C:\Users\Akarshit Gupta\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000 > "C:\Users\Akarshit Gupta\Documents\New project\backend\backend.log" 2>&1
