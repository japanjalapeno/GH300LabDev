# Azure Web App Deployment Script
param(
    [Parameter(Mandatory=$true)]
    [string]$ResourceGroupName,
    
    [Parameter(Mandatory=$true)]
    [string]$WebAppName,
    
    [string]$Location = "East US",
    [string]$PlanName = "$WebAppName-plan"
)

Write-Host "Deploying to Azure Web Apps..." -ForegroundColor Green

# Login to Azure (uncomment if needed)
# az login

# Create resource group
Write-Host "Creating resource group: $ResourceGroupName" -ForegroundColor Yellow
az group create --name $ResourceGroupName --location $Location

# Create App Service Plan
Write-Host "Creating App Service Plan: $PlanName" -ForegroundColor Yellow
az appservice plan create --name $PlanName --resource-group $ResourceGroupName --sku FREE --is-linux

# Create Web App
Write-Host "Creating Web App: $WebAppName" -ForegroundColor Yellow
az webapp create --resource-group $ResourceGroupName --plan $PlanName --name $WebAppName --runtime "PYTHON|3.9"

# Configure startup file
Write-Host "Configuring startup file..." -ForegroundColor Yellow
az webapp config set --resource-group $ResourceGroupName --name $WebAppName --startup-file "startup.py"

# Deploy code
Write-Host "Deploying application code..." -ForegroundColor Yellow
az webapp deployment source config-zip --resource-group $ResourceGroupName --name $WebAppName --src "deployment.zip"

Write-Host "Deployment completed!" -ForegroundColor Green
Write-Host "Your app is available at: https://$WebAppName.azurewebsites.net" -ForegroundColor Cyan
