# Azhar E-Commerce Global 🛒

A comprehensive full-stack e-commerce application with Flask backend, responsive frontend, and enterprise-grade testing infrastructure.

## 🌟 Features

- **🎯 Full-Stack Architecture**: Complete e-commerce solution with modern web technologies
- **🔧 RESTful API**: Robust backend API with product management, order processing, and inventory tracking
- **💾 Database**: SQLite database with realistic sample data (30+ products)
- **🛍️ Shopping Experience**: Interactive cart management with real-time updates
- **📱 Responsive Design**: Mobile-friendly UI that works across all devices
- **☁️ Cloud Ready**: Pre-configured for Azure Web Apps deployment
- **🧪 Comprehensive Testing**: 54+ automated tests covering unit, integration, and performance testing
- **🔒 Security Assessed**: OWASP Top 10 security evaluation included
- **⚡ Performance Optimized**: Fast response times with in-memory database option

## 🏗️ Project Structure

```
azharappglobal/
├── 📂 backend/                 # Flask application
│   └── app.py                  # Main Flask application with API routes
├── 📂 frontend/                # Frontend assets  
│   ├── index.html             # Main HTML page
│   ├── 📂 css/
│   │   └── styles.css         # Responsive CSS styling
│   └── 📂 js/
│       └── app.js             # Interactive JavaScript
├── 📂 tests/                   # Comprehensive test suite
│   ├── conftest.py            # Test configuration and fixtures
│   ├── test_database.py       # Unit tests for database operations
│   ├── test_api.py            # Integration tests for API endpoints
│   └── test_edge_cases.py     # Performance and security tests
├── 📄 requirements.txt         # Python dependencies
├── 📄 pytest.ini             # Test configuration
├── 📄 run_tests.py            # Cross-platform test runner
├── 📄 run_tests.ps1           # PowerShell test runner
├── 📄 run_tests.sh            # Bash test runner
├── 📄 deploy-azure.ps1        # Azure deployment script
├── 📄 package-for-deployment.ps1  # Packaging script
├── 📄 startup.py              # Azure startup configuration
├── 📄 web.config              # Azure web configuration
└── 📄 TEST_RESULTS.md         # Detailed test results and analysis
```

## 🚀 Quick Start

### Prerequisites
- Python 3.8+ installed
- Git (for cloning)
- Modern web browser

### 1. Clone and Setup
```bash
git clone https://github.com/ibnehussain/azharappglobal.git
cd azharappglobal
pip install -r requirements.txt
```

### 2. Run the Application
```bash
# Option 1: Using the test runner (recommended)
python run_tests.py run

# Option 2: Direct Flask execution
cd backend
python app.py
```

### 3. Access the Application
Open your browser and navigate to: `http://localhost:5000`

## 🧪 Testing

### Run All Tests
```bash
# Complete test suite with coverage
python run_tests.py all --coverage

# Quick tests only
python run_tests.py test --type fast

# Specific test categories
python run_tests.py test --type unit      # Database tests
python run_tests.py test --type api       # API endpoint tests
python run_tests.py test --type performance  # Performance tests
```

### Test Results Summary
- **54 Tests Implemented**
- **47 Tests Passing** (87% success rate)
- **Categories**: Unit, Integration, API, Performance, Security
- **Coverage**: Database operations, API endpoints, error handling, edge cases

### PowerShell (Windows)
```powershell
.\run_tests.ps1 all -Coverage -Verbose
```

## 📊 Sample Data

The application comes pre-loaded with realistic e-commerce data:

### Product Categories (30+ Items)
- **💻 Electronics**: MacBook Pro, Dell XPS, iPad Air, Samsung Galaxy Tab
- **🎧 Audio**: Sony WH-1000XM5, AirPods Pro, JBL speakers, Audio-Technica headphones
- **🎮 Gaming**: PlayStation 5, Xbox Series X, Nintendo Switch, Gaming peripherals
- **⌚ Smart Devices**: Apple Watch, Fitbit, Amazon Echo, Google Nest Hub
- **🔌 Accessories**: Power banks, USB hubs, Laptop stands, Wireless chargers
- **📸 Photography**: Canon EOS R5, Sony A7 IV, GoPro, DJI drones
- **🏠 Home & Kitchen**: Dyson vacuum, Instant Pot, Coffee makers, Robot vacuum
- **👜 Fashion**: Premium cases, Backpacks, Watch bands

### API Endpoints

| Endpoint | Method | Description | Example |
|----------|--------|-------------|---------|
| `/api/products` | GET | Get all available products | `curl http://localhost:5000/api/products` |
| `/api/products/{id}` | GET | Get specific product details | `curl http://localhost:5000/api/products/1` |
| `/api/orders` | POST | Create a new order | See order creation example below |
| `/api/orders` | GET | Get all orders | `curl http://localhost:5000/api/orders` |
| `/api/orders/{id}` | GET | Get specific order | `curl http://localhost:5000/api/orders/1` |
| `/api/health` | GET | Application health check | `curl http://localhost:5000/api/health` |

### Example Order Creation
```bash
curl -X POST http://localhost:5000/api/orders \
  -H "Content-Type: application/json" \
  -d '{
    "items": [
      {
        "id": 1,
        "name": "MacBook Pro 14\"",
        "price": 1999.99,
        "quantity": 1
      }
    ]
  }'
```

## ☁️ Azure Deployment

### Automated Deployment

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

### Prerequisites
- Azure CLI installed and configured
- Azure subscription with resource creation permissions

### Deploy to Azure
```powershell
# Package the application
.\package-for-deployment.ps1

# Deploy to Azure (replace with your values)
.\deploy-azure.ps1 -ResourceGroupName "azhar-ecommerce-rg" -WebAppName "azhar-global-store"
```

### Manual Deployment
1. Create Azure Web App with Python 3.9 runtime
2. Upload `deployment.zip` through Azure Portal
3. Configure startup file: `startup.py`
4. Set environment variables if needed

## 🔒 Security Assessment

**Current Security Score: 3/10** ⚠️

### Identified Vulnerabilities (OWASP Top 10)
- **A01: Broken Access Control** - No authentication/authorization
- **A03: Injection** - Limited input validation  
- **A02: Cryptographic Failures** - No data encryption
- **A04: Insecure Design** - Missing rate limiting and audit logging
- **A05: Security Misconfiguration** - Overly permissive CORS

### Recommended Fixes
1. **Implement Authentication**: JWT-based user authentication
2. **Add Input Validation**: Comprehensive request validation
3. **Enable Rate Limiting**: Prevent API abuse
4. **Configure CORS**: Restrict to specific domains
5. **Add Security Headers**: Implement HTTPS, CSP, HSTS
6. **Audit Logging**: Track all user actions
7. **Data Encryption**: Encrypt sensitive information

## 🔧 Development

### Adding New Features
```bash
# Create feature branch
git checkout -b feature/new-functionality

# Run tests while developing
python run_tests.py test --type fast

# Run full test suite before committing
python run_tests.py all --coverage
```

### Code Quality
- **Test Coverage**: Maintain >85% test coverage
- **Code Style**: Follow PEP 8 guidelines  
- **Documentation**: Update README for new features
- **Security**: Run OWASP assessment for new endpoints

## 📈 Performance Metrics

### Current Performance
- **Response Time**: < 1 second for product queries
- **Concurrent Users**: Tested with 10 simultaneous requests
- **Database**: In-memory SQLite for development (fast)
- **Test Execution**: 54 tests complete in ~5 seconds

### Optimization Opportunities
- Implement database indexing for production
- Add caching layer (Redis)
- Optimize frontend asset loading
- Implement CDN for static files

## 🛠️ Tech Stack

### Backend
- **Framework**: Flask 2.3.3
- **Database**: SQLite (development), PostgreSQL (production recommended)
- **CORS**: Flask-CORS for cross-origin requests
- **Environment**: python-dotenv for configuration

### Frontend  
- **HTML5**: Semantic markup
- **CSS3**: Responsive design with Flexbox/Grid
- **JavaScript**: Vanilla JS with modern ES6+ features
- **AJAX**: Fetch API for backend communication

### Testing
- **Framework**: pytest 7.4.0
- **Flask Testing**: pytest-flask for Flask integration
- **Coverage**: pytest-cov for code coverage reporting
- **Mocking**: unittest.mock for isolated testing

### Deployment
- **Cloud Platform**: Microsoft Azure Web Apps
- **Web Server**: Gunicorn (production)
- **Process Manager**: Azure Process Manager
- **Monitoring**: Azure Application Insights (configurable)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Run tests (`python run_tests.py all`)
4. Commit changes (`git commit -m 'Add amazing feature'`)
5. Push to branch (`git push origin feature/amazing-feature`)
6. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍💻 Author

**Azhar Uddin**
- GitHub: [@ibnehussain](https://github.com/ibnehussain)
- Repository: [azharappglobal](https://github.com/ibnehussain/azharappglobal)

## 🙏 Acknowledgments

- Flask community for the excellent web framework
- OWASP for security best practices
- Microsoft Azure for cloud hosting platform
- Open source testing tools that made comprehensive testing possible

---

**⭐ Star this repository if you found it helpful!** 

*Built with ❤️ for modern e-commerce solutions*
