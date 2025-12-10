# Azhar E-Commerce Demo App

A full-stack e-commerce website with HTML+CSS+JavaScript frontend and Python Flask backend, deployable to Azure Web Apps.

## Features

- **Frontend**: Responsive e-commerce website with product catalog, shopping cart, and checkout
- **Backend**: RESTful API with product management, order processing, and inventory tracking
- **Database**: SQLite database for products and orders
- **Cart Management**: Real-time cart updates and persistent shopping experience
- **Azure Ready**: Configured for Azure Web Apps deployment

## Local Development

### Backend Setup

1. Install Python dependencies:
```bash
pip install -r requirements.txt
```

2. Run the Flask server:
```bash
cd backend
python app.py
```

### Frontend Setup

Open `frontend/index.html` in a web browser or use the integrated server at `http://localhost:5000`

## Azure Web Apps Deployment

### Prerequisites

1. Install Azure CLI: https://docs.microsoft.com/en-us/cli/azure/install-azure-cli
2. Azure subscription with access to create resources

### Deployment Steps

1. **Package the application:**
```powershell
.\package-for-deployment.ps1
```

2. **Deploy to Azure:**
```powershell
.\deploy-azure.ps1 -ResourceGroupName "your-resource-group" -WebAppName "your-unique-app-name"
```

3. **Manual deployment via Azure Portal:**
   - Upload `deployment.zip` through Azure Portal
   - Or use Azure CLI: `az webapp deployment source config-zip`

### Configuration

- **Runtime**: Python 3.9
- **Startup File**: `startup.py`
- **App Settings**: Configure environment variables in Azure Portal if needed

### Post-Deployment

1. Your app will be available at: `https://your-app-name.azurewebsites.net`
2. Check logs in Azure Portal if there are any issues
3. Database will be created automatically on first run

## Project Structure

```
├── frontend/              # Frontend files (served by Flask)
├── backend/              # Flask API application
├── deployment.zip        # Generated deployment package
├── requirements.txt      # Python dependencies
├── web.config           # Azure Web Apps configuration
├── startup.py           # Azure startup script
└── deploy-azure.ps1     # Deployment script
```

## Troubleshooting

- **Database Issues**: Check that SQLite file has proper permissions
- **Static Files**: Ensure frontend files are being served correctly
- **CORS**: Verify CORS settings for cross-origin requests
- **Logs**: Check Azure Application Insights or Log Stream for errors

## API Endpoints

- `GET /` - Serve frontend application
- `GET /api/products` - Get all products
- `GET /api/products/{id}` - Get specific product
- `POST /api/orders` - Create new order
- `GET /api/orders` - Get all orders
- `GET /api/health` - Health check with database status
