$ErrorActionPreference = "Stop"

$ProjectRoot = Split-Path -Parent $PSScriptRoot

Write-Host "Running backend tests..."
Push-Location $ProjectRoot
try {
    python -m pytest --basetemp .pytest-tmp -q
    Write-Host "Building frontend..."
    Push-Location (Join-Path $ProjectRoot "frontend")
    try {
        npm run build
    }
    finally {
        Pop-Location
    }
}
finally {
    Pop-Location
}

Write-Host "Project verification completed successfully."
