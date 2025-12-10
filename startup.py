import os
import sys

# Add the current directory to Python path
current_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, current_dir)

# Import and run the Flask app
if __name__ == "__main__":
    from backend.app import app
    
    # Get port from environment variable (Azure sets this)
    port = int(os.environ.get('PORT', 8000))
    
    # Run the app
    app.run(host='0.0.0.0', port=port, debug=False)
