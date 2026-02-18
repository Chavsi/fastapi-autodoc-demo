# Run backend desde raíz del proyecto
Set-Location "$PSScriptRoot\backend"
& ".\.venv\Scripts\uvicorn.exe" app.main:app --reload --port 8000
