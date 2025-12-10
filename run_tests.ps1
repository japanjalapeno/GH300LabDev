# Test Runner Scripts for Windows and Unix

## Windows PowerShell Scripts

# run_tests.ps1 - Complete test runner
param(
    [Parameter(Position=0)]
    [ValidateSet("test", "install", "style", "run", "all")]
    [string]$Action = "all",
    
    [ValidateSet("all", "unit", "api", "integration", "performance", "edge_cases", "fast")]
    [string]$Type = "all",
    
    [switch]$Verbose,
    [switch]$Coverage
)

Write-Host "🧪 Azhar E-Commerce Demo App Test Runner" -ForegroundColor Green
Write-Host "📁 Working directory: $(Get-Location)" -ForegroundColor Blue

# Build Python command arguments
$pythonArgs = @("run_tests.py", $Action)

if ($Type -ne "all") {
    $pythonArgs += "--type", $Type
}

if ($Verbose) {
    $pythonArgs += "--verbose"
}

if ($Coverage) {
    $pythonArgs += "--coverage"
}

# Execute the Python test runner
try {
    & python $pythonArgs
    if ($LASTEXITCODE -ne 0) {
        Write-Host "❌ Test runner failed!" -ForegroundColor Red
        exit $LASTEXITCODE
    }
} catch {
    Write-Host "❌ Error running test runner: $_" -ForegroundColor Red
    exit 1
}

# Quick test commands for development

## Install dependencies only
# .\run_tests.ps1 install

## Run only fast tests
# .\run_tests.ps1 test -Type fast -Verbose

## Run tests with coverage
# .\run_tests.ps1 test -Coverage

## Run specific test types
# .\run_tests.ps1 test -Type unit
# .\run_tests.ps1 test -Type api
# .\run_tests.ps1 test -Type performance

## Check code style
# .\run_tests.ps1 style

## Run the app locally
# .\run_tests.ps1 run

## Run everything (install, style, tests with coverage)
# .\run_tests.ps1 all -Coverage -Verbose