$logPath = "C:\Users\Akarshit Gupta\Documents\New project\backend\backend.log"
Start-Transcript -Path $logPath -Append | Out-Null
$env:PYTHONPATH = "C:\Users\Akarshit Gupta\Documents\New project\backend"
Set-Location "C:\Users\Akarshit Gupta\Documents\New project\backend"
& "C:\Users\Akarshit Gupta\.cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe" -m uvicorn app.main:app --host 127.0.0.1 --port 8000
Stop-Transcript | Out-Null
