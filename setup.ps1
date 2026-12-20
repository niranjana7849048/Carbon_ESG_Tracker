$ErrorActionPreference = "Stop"
python -m pip install -r requirements.txt
Write-Host "Dependencies installed."
Write-Host "Start Docker databases with: docker compose up -d"
