Write-Host "Packaging application for Azure deployment..." -ForegroundColor Green

# Create deployment directory
$deployDir = "deployment"
if (Test-Path $deployDir) {
    Remove-Item $deployDir -Recurse -Force
}
New-Item -ItemType Directory -Path $deployDir

# Copy application files
Write-Host "Copying application files..." -ForegroundColor Yellow
Copy-Item "backend" -Destination "$deployDir/backend" -Recurse
Copy-Item "frontend" -Destination "$deployDir/frontend" -Recurse
Copy-Item "requirements.txt" -Destination "$deployDir/"
Copy-Item "web.config" -Destination "$deployDir/"
Copy-Item "startup.py" -Destination "$deployDir/"

# Create .deployment file for Azure
@"
[config]
SCM_DO_BUILD_DURING_DEPLOYMENT=true
"@ | Out-File -FilePath "$deployDir/.deployment" -Encoding utf8

# Create zip file
Write-Host "Creating deployment package..." -ForegroundColor Yellow
if (Test-Path "deployment.zip") {
    Remove-Item "deployment.zip" -Force
}

Compress-Archive -Path "$deployDir/*" -DestinationPath "deployment.zip"

# Cleanup
Remove-Item $deployDir -Recurse -Force

Write-Host "Deployment package created: deployment.zip" -ForegroundColor Green
Write-Host "Ready for Azure Web Apps deployment!" -ForegroundColor Cyan
