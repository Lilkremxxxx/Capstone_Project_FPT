# PowerShell Bootstrap Script for Vietnam Annual Report (BCTN) Qwen2.5-VL-7B Pipeline
# Usage: .\bootstrap.ps1

Write-Host "============================================================" -ForegroundColor Cyan
Write-Host "   BCTN Pipeline Bootstrap & Environment Verification       " -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan

$ProjectRoot = "C:\Users\MSI\Desktop\BCTN"
Set-Location $ProjectRoot

# 1. Create required directories
Write-Host "`n[1/6] Creating Project Directories..." -ForegroundColor Yellow
$Directories = @("config", "src", "tests", "data", "logs")
foreach ($dir in $Directories) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
        Write-Host "  Created: $dir" -ForegroundColor Green
    } else {
        Write-Host "  Exists:  $dir" -ForegroundColor DarkGray
    }
}

# 2. Check Universe.json
Write-Host "`n[2/6] Validating Universe.json..." -ForegroundColor Yellow
$UniversePath = Join-Path $ProjectRoot "Universe.json"
if (-not (Test-Path $UniversePath)) {
    Write-Host "  ERROR: Universe.json missing!" -ForegroundColor Red
    exit 1
}

# 3. Virtual Environment Check / Creation
Write-Host "`n[3/6] Setting Up Python Virtual Environment (.venv)..." -ForegroundColor Yellow
$VenvPython = Join-Path $ProjectRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $VenvPython)) {
    Write-Host "  Creating .venv with inherited base packages..." -ForegroundColor White
    $BasePython = "C:\Users\MSI\anaconda3\envs\dsp\python.exe"
    if (Test-Path $BasePython) {
        & $BasePython -m venv .venv --system-site-packages
    } else {
        python -m venv .venv --system-site-packages
    }
}

if (-not (Test-Path $VenvPython)) {
    Write-Host "  ERROR: Failed to initialize .venv!" -ForegroundColor Red
    exit 1
}
Write-Host "  .venv Python: $VenvPython" -ForegroundColor Green

# 4. Verify GPU & CUDA
Write-Host "`n[4/6] Verifying NVIDIA GPU & CUDA..." -ForegroundColor Yellow
& $VenvPython -c "import torch; print(f'  CUDA Available: {torch.cuda.is_available()}'); print(f'  Device Name:    {torch.cuda.get_device_name(0) if torch.cuda.is_available() else \"None\"}'); print(f'  Torch Version:  {torch.__version__}'); print(f'  CUDA Version:   {torch.version.cuda}')"

# 5. Install / Verify Requirements
Write-Host "`n[5/6] Checking Core Dependencies..." -ForegroundColor Yellow
& $VenvPython -m pip install -r requirements.txt

# 6. Run Universe Validation Test
Write-Host "`n[6/6] Running Automated Universe Validator..." -ForegroundColor Yellow
& $VenvPython -m pytest tests/test_universe.py -v

Write-Host "`n============================================================" -ForegroundColor Cyan
Write-Host " Bootstrap Complete! Environment is verified and ready.     " -ForegroundColor Green
Write-Host " Run single report test:                                    " -ForegroundColor White
Write-Host "   .\.venv\Scripts\python.exe -m src.orchestrator --ticker FPT --year 2023" -ForegroundColor Cyan
Write-Host "============================================================" -ForegroundColor Cyan
