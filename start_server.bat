@'
@echo off
pushd %~dp0
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
popd
'@ | Out-File -Encoding ascii -FilePath .\start_server.bat
