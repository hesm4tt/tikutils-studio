$ErrorActionPreference = 'Stop'
python fetch_backend.py
if ($LASTEXITCODE -ne 0) { throw 'Backend fetch failed.' }
python -m PyInstaller --noconfirm --clean --onedir --windowed --name TikUtils-Studio --add-data 'LICENSE;.' --add-data 'THIRD_PARTY_NOTICES.md;.' --add-data 'licenses;licenses' app.py
if ($LASTEXITCODE -ne 0) { throw 'PyInstaller build failed.' }
