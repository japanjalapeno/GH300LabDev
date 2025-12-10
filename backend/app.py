from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import sqlite3
import json
from datetime import datetime
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)  # Enable CORS for frontend communication

# Database configuration - use in-memory DB if configured
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
USE_MEMORY_DB = os.getenv('USE_MEMORY_DB', 'false').lower() == 'true'
DATABASE = ':memory:' if USE_MEMORY_DB else os.path.join(BASE_DIR, 'ecommerce.db')

# Global connection for in-memory database persistence
_memory_db_connection = None

def get_db_connection():
    """Get database connection with error handling"""
    global _memory_db_connection
    
    try:
        if USE_MEMORY_DB:
            # For in-memory DB, reuse the same connection to persist data
            if _memory_db_connection is None:
                _memory_db_connection = sqlite3.connect(DATABASE, check_same_thread=False)
                _memory_db_connection.row_factory = sqlite3.Row
                # Initialize database immediately for in-memory
                _init_memory_db(_memory_db_connection)
            return _memory_db_connection
        else:
            # Regular file-based database
            conn = sqlite3.connect(DATABASE)
            conn.row_factory = sqlite3.Row
            return conn
    except Exception as e:
        app.logger.error(f"Database connection error: {e}")
        return None

def _init_memory_db(conn):
    """Initialize in-memory database with tables and data"""
    cursor = conn.cursor()
    
    # Create products table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            image TEXT,
            category TEXT,
            stock INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            items TEXT NOT NULL,
            total REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Insert realistic sample products
    sample_products = [
        # Electronics - Computers & Accessories
        ('MacBook Pro 14"', 'Apple MacBook Pro 14-inch with M2 chip, 16GB RAM, 512GB SSD', 1999.99, 'https://images.unsplash.com/photo-1541807084-5c52b6b3adef?w=300&h=200&fit=crop', 'Electronics', 15),
        ('Dell XPS 13', 'Dell XPS 13 laptop with Intel i7, 16GB RAM, 1TB SSD', 1299.99, 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=300&h=200&fit=crop', 'Electronics', 25),
        ('iPad Air', 'Apple iPad Air 10.9-inch with WiFi, 64GB storage', 599.99, 'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=300&h=200&fit=crop', 'Electronics', 40),
        ('Samsung Galaxy Tab', 'Samsung Galaxy Tab S8 11-inch Android tablet', 449.99, 'https://images.unsplash.com/photo-1559526324-593bc54ea548?w=300&h=200&fit=crop', 'Electronics', 30),
        
        # Audio Equipment
        ('Sony WH-1000XM5', 'Premium wireless noise-canceling headphones', 399.99, 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300&h=200&fit=crop', 'Audio', 60),
        ('AirPods Pro', 'Apple AirPods Pro with active noise cancellation', 249.99, 'https://images.unsplash.com/photo-1572569511254-d8f925fe2cbb?w=300&h=200&fit=crop', 'Audio', 80),
        ('JBL Charge 5', 'Portable Bluetooth speaker with powerbank feature', 179.99, 'https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=300&h=200&fit=crop', 'Audio', 45),
        ('Audio-Technica ATH-M50x', 'Professional studio monitor headphones', 149.99, 'https://images.unsplash.com/photo-1484704324500-b23545a848dc?w=300&h=200&fit=crop', 'Audio', 35),
        
        # Smart Devices
        ('Apple Watch Series 9', 'Latest Apple Watch with health monitoring', 399.99, 'https://images.unsplash.com/photo-1434493789847-2f02dc6ca35d?w=300&h=200&fit=crop', 'Wearables', 50),
        ('Fitbit Versa 4', 'Fitness smartwatch with GPS and health tracking', 199.99, 'https://images.unsplash.com/photo-1508685096489-7aacd43bd3b1?w=300&h=200&fit=crop', 'Wearables', 70),
        ('Amazon Echo Dot', 'Smart speaker with Alexa voice assistant', 49.99, 'https://images.unsplash.com/photo-1543512214-318c7553f230?w=300&h=200&fit=crop', 'Smart Home', 120),
        ('Google Nest Hub', 'Smart display with Google Assistant', 99.99, 'https://images.unsplash.com/photo-1558618047-3c8c76ca7d13?w=300&h=200&fit=crop', 'Smart Home', 85),
        
        # Gaming
        ('PlayStation 5', 'Sony PlayStation 5 gaming console', 499.99, 'https://images.unsplash.com/photo-1606144042614-b2417e99c4e3?w=300&h=200&fit=crop', 'Gaming', 10),
        ('Xbox Series X', 'Microsoft Xbox Series X gaming console', 499.99, 'https://images.unsplash.com/photo-1621259182978-fbf93132d53d?w=300&h=200&fit=crop', 'Gaming', 12),
        ('Nintendo Switch OLED', 'Nintendo Switch OLED model gaming console', 349.99, 'https://images.unsplash.com/photo-1578303512597-81e6cc155b3e?w=300&h=200&fit=crop', 'Gaming', 35),
        ('Razer DeathAdder V3', 'Gaming mouse with high precision sensor', 89.99, 'https://images.unsplash.com/photo-1527814050087-3793815479db?w=300&h=200&fit=crop', 'Gaming', 90),
        
        # Accessories
        ('Anker PowerBank 20K', '20000mAh portable charger with fast charging', 59.99, 'https://images.unsplash.com/photo-1609592142085-88d1b71c07b8?w=300&h=200&fit=crop', 'Accessories', 150),
        ('USB-C Hub Pro', 'Multi-port USB-C hub with 4K HDMI and PD charging', 79.99, 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=300&h=200&fit=crop', 'Accessories', 100),
        ('Laptop Stand Aluminum', 'Adjustable aluminum laptop stand for ergonomic setup', 49.99, 'https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=300&h=200&fit=crop', 'Accessories', 80),
        ('Wireless Charging Pad', 'Fast wireless charging pad for smartphones', 29.99, 'https://images.unsplash.com/photo-1585776245991-cf89dd7fc73a?w=300&h=200&fit=crop', 'Accessories', 200),
        
        # Cameras & Photography
        ('Canon EOS R5', 'Professional mirrorless camera with 45MP sensor', 3899.99, 'https://images.unsplash.com/photo-1502920917128-1aa500764cbd?w=300&h=200&fit=crop', 'Photography', 8),
        ('Sony A7 IV', 'Full-frame mirrorless camera for professionals', 2498.99, 'https://images.unsplash.com/photo-1516961230061-7b16e3e2d7c4?w=300&h=200&fit=crop', 'Photography', 12),
        ('GoPro Hero 12', 'Ultra-portable action camera with 4K recording', 399.99, 'https://images.unsplash.com/photo-1551698618-1dfe5d97d256?w=300&h=200&fit=crop', 'Photography', 45),
        ('DJI Mini 3', 'Compact drone with 4K camera and intelligent features', 759.99, 'https://images.unsplash.com/photo-1473968512647-3e447244af8f?w=300&h=200&fit=crop', 'Photography', 20),
        
        # Home & Kitchen
        ('Dyson V15 Detect', 'Cordless vacuum with laser dust detection', 749.99, 'https://images.unsplash.com/photo-1558618047-b7b19b6d7c5b?w=300&h=200&fit=crop', 'Home', 25),
        ('Instant Pot Duo', '7-in-1 electric pressure cooker, 6 quart', 89.99, 'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=300&h=200&fit=crop', 'Home', 60),
        ('Nespresso Vertuo', 'Coffee and espresso maker with milk frother', 199.99, 'https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=300&h=200&fit=crop', 'Home', 40),
        ('Robot Vacuum', 'Smart robot vacuum with mapping and app control', 299.99, 'https://images.unsplash.com/photo-1558618047-b23545a848dc?w=300&h=200&fit=crop', 'Home', 35),
        
        # Fashion & Accessories
        ('Apple Watch Band', 'Premium leather band for Apple Watch', 79.99, 'https://images.unsplash.com/photo-1434493789847-2f02dc6ca35d?w=300&h=200&fit=crop', 'Fashion', 120),
        ('Wireless Earbuds Case', 'Protective case for AirPods with carabiner', 24.99, 'https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=300&h=200&fit=crop', 'Fashion', 180),
        ('Phone Case Pro Max', 'Protective case for iPhone with MagSafe', 39.99, 'https://images.unsplash.com/photo-1556656793-08538906a9f8?w=300&h=200&fit=crop', 'Fashion', 250),
        ('Laptop Backpack', 'Premium laptop backpack with USB charging port', 89.99, 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=300&h=200&fit=crop', 'Fashion', 90)
    ]
    
    cursor.executemany('''
        INSERT INTO products (name, description, price, image, category, stock)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', sample_products)
    
    # Insert sample orders for testing
    sample_orders = [
        ('[{"id": 1, "name": "MacBook Pro 14\\"", "price": 1999.99, "quantity": 1}]', 1999.99, 'delivered'),
        ('[{"id": 5, "name": "Sony WH-1000XM5", "price": 399.99, "quantity": 2}, {"id": 11, "name": "Amazon Echo Dot", "price": 49.99, "quantity": 1}]', 849.97, 'shipped'),
        ('[{"id": 13, "name": "PlayStation 5", "price": 499.99, "quantity": 1}, {"id": 16, "name": "Razer DeathAdder V3", "price": 89.99, "quantity": 1}]', 589.98, 'processing'),
        ('[{"id": 21, "name": "Canon EOS R5", "price": 3899.99, "quantity": 1}]', 3899.99, 'confirmed'),
        ('[{"id": 17, "name": "Anker PowerBank 20K", "price": 59.99, "quantity": 3}, {"id": 20, "name": "Wireless Charging Pad", "price": 29.99, "quantity": 2}]', 239.95, 'delivered')
    ]
    
    for items, total, status in sample_orders:
        cursor.execute('''
            INSERT INTO orders (items, total, status, created_at)
            VALUES (?, ?, ?, datetime('now', '-' || abs(random() % 30) || ' days'))
        ''', (items, total, status))
    
    conn.commit()

def init_db():
    """Initialize the database with tables"""
    if USE_MEMORY_DB:
        # In-memory DB is initialized in get_db_connection()
        app.logger.info("Using in-memory database")
        return
    
    conn = get_db_connection()
    if not conn:
        app.logger.error("Failed to initialize database")
        return
        
    cursor = conn.cursor()
    
    # Create products table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            price REAL NOT NULL,
            image TEXT,
            category TEXT,
            stock INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create orders table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            items TEXT NOT NULL,
            total REAL NOT NULL,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Insert sample products if none exist
    cursor.execute('SELECT COUNT(*) FROM products')
    if cursor.fetchone()[0] == 0:
        # Use the same realistic sample data for file-based DB
        sample_products = [
            # Electronics - Computers & Accessories
            ('MacBook Pro 14"', 'Apple MacBook Pro 14-inch with M2 chip, 16GB RAM, 512GB SSD', 1999.99, 'https://images.unsplash.com/photo-1541807084-5c52b6b3adef?w=300&h=200&fit=crop', 'Electronics', 15),
            ('Dell XPS 13', 'Dell XPS 13 laptop with Intel i7, 16GB RAM, 1TB SSD', 1299.99, 'https://images.unsplash.com/photo-1496181133206-80ce9b88a853?w=300&h=200&fit=crop', 'Electronics', 25),
            ('iPad Air', 'Apple iPad Air 10.9-inch with WiFi, 64GB storage', 599.99, 'https://images.unsplash.com/photo-1544244015-0df4b3ffc6b0?w=300&h=200&fit=crop', 'Electronics', 40),
            ('Samsung Galaxy Tab', 'Samsung Galaxy Tab S8 11-inch Android tablet', 449.99, 'https://images.unsplash.com/photo-1559526324-593bc54ea548?w=300&h=200&fit=crop', 'Electronics', 30),
            
            # Audio Equipment
            ('Sony WH-1000XM5', 'Premium wireless noise-canceling headphones', 399.99, 'https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=300&h=200&fit=crop', 'Audio', 60),
            ('AirPods Pro', 'Apple AirPods Pro with active noise cancellation', 249.99, 'https://images.unsplash.com/photo-1572569511254-d8f925fe2cbb?w=300&h=200&fit=crop', 'Audio', 80),
            ('JBL Charge 5', 'Portable Bluetooth speaker with powerbank feature', 179.99, 'https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=300&h=200&fit=crop', 'Audio', 45),
            ('Audio-Technica ATH-M50x', 'Professional studio monitor headphones', 149.99, 'https://images.unsplash.com/photo-1484704324500-b23545a848dc?w=300&h=200&fit=crop', 'Audio', 35),
            
            # Smart Devices
            ('Apple Watch Series 9', 'Latest Apple Watch with health monitoring', 399.99, 'https://images.unsplash.com/photo-1434493789847-2f02dc6ca35d?w=300&h=200&fit=crop', 'Wearables', 50),
            ('Fitbit Versa 4', 'Fitness smartwatch with GPS and health tracking', 199.99, 'https://images.unsplash.com/photo-1508685096489-7aacd43bd3b1?w=300&h=200&fit=crop', 'Wearables', 70),
            ('Amazon Echo Dot', 'Smart speaker with Alexa voice assistant', 49.99, 'https://images.unsplash.com/photo-1543512214-318c7553f230?w=300&h=200&fit=crop', 'Smart Home', 120),
            ('Google Nest Hub', 'Smart display with Google Assistant', 99.99, 'https://images.unsplash.com/photo-1558618047-3c8c76ca7d13?w=300&h=200&fit=crop', 'Smart Home', 85),
            
            # Gaming
            ('PlayStation 5', 'Sony PlayStation 5 gaming console', 499.99, 'https://images.unsplash.com/photo-1606144042614-b2417e99c4e3?w=300&h=200&fit=crop', 'Gaming', 10),
            ('Xbox Series X', 'Microsoft Xbox Series X gaming console', 499.99, 'https://images.unsplash.com/photo-1621259182978-fbf93132d53d?w=300&h=200&fit=crop', 'Gaming', 12),
            ('Nintendo Switch OLED', 'Nintendo Switch OLED model gaming console', 349.99, 'https://images.unsplash.com/photo-1578303512597-81e6cc155b3e?w=300&h=200&fit=crop', 'Gaming', 35),
            ('Razer DeathAdder V3', 'Gaming mouse with high precision sensor', 89.99, 'https://images.unsplash.com/photo-1527814050087-3793815479db?w=300&h=200&fit=crop', 'Gaming', 90),
            
            # Accessories
            ('Anker PowerBank 20K', '20000mAh portable charger with fast charging', 59.99, 'https://images.unsplash.com/photo-1609592142085-88d1b71c07b8?w=300&h=200&fit=crop', 'Accessories', 150),
            ('USB-C Hub Pro', 'Multi-port USB-C hub with 4K HDMI and PD charging', 79.99, 'https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=300&h=200&fit=crop', 'Accessories', 100),
            ('Laptop Stand Aluminum', 'Adjustable aluminum laptop stand for ergonomic setup', 49.99, 'https://images.unsplash.com/photo-1527864550417-7fd91fc51a46?w=300&h=200&fit=crop', 'Accessories', 80),
            ('Wireless Charging Pad', 'Fast wireless charging pad for smartphones', 29.99, 'https://images.unsplash.com/photo-1585776245991-cf89dd7fc73a?w=300&h=200&fit=crop', 'Accessories', 200),
            
            # Cameras & Photography
            ('Canon EOS R5', 'Professional mirrorless camera with 45MP sensor', 3899.99, 'https://images.unsplash.com/photo-1502920917128-1aa500764cbd?w=300&h=200&fit=crop', 'Photography', 8),
            ('Sony A7 IV', 'Full-frame mirrorless camera for professionals', 2498.99, 'https://images.unsplash.com/photo-1516961230061-7b16e3e2d7c4?w=300&h=200&fit=crop', 'Photography', 12),
            ('GoPro Hero 12', 'Ultra-portable action camera with 4K recording', 399.99, 'https://images.unsplash.com/photo-1551698618-1dfe5d97d256?w=300&h=200&fit=crop', 'Photography', 45),
            ('DJI Mini 3', 'Compact drone with 4K camera and intelligent features', 759.99, 'https://images.unsplash.com/photo-1473968512647-3e447244af8f?w=300&h=200&fit=crop', 'Photography', 20),
            
            # Home & Kitchen
            ('Dyson V15 Detect', 'Cordless vacuum with laser dust detection', 749.99, 'https://images.unsplash.com/photo-1558618047-b7b19b6d7c5b?w=300&h=200&fit=crop', 'Home', 25),
            ('Instant Pot Duo', '7-in-1 electric pressure cooker, 6 quart', 89.99, 'https://images.unsplash.com/photo-1556909114-f6e7ad7d3136?w=300&h=200&fit=crop', 'Home', 60),
            ('Nespresso Vertuo', 'Coffee and espresso maker with milk frother', 199.99, 'https://images.unsplash.com/photo-1495474472287-4d71bcdd2085?w=300&h=200&fit=crop', 'Home', 40),
            ('Robot Vacuum', 'Smart robot vacuum with mapping and app control', 299.99, 'https://images.unsplash.com/photo-1558618047-b23545a848dc?w=300&h=200&fit=crop', 'Home', 35),
            
            # Fashion & Accessories
            ('Apple Watch Band', 'Premium leather band for Apple Watch', 79.99, 'https://images.unsplash.com/photo-1434493789847-2f02dc6ca35d?w=300&h=200&fit=crop', 'Fashion', 120),
            ('Wireless Earbuds Case', 'Protective case for AirPods with carabiner', 24.99, 'https://images.unsplash.com/photo-1590658268037-6bf12165a8df?w=300&h=200&fit=crop', 'Fashion', 180),
            ('Phone Case Pro Max', 'Protective case for iPhone with MagSafe', 39.99, 'https://images.unsplash.com/photo-1556656793-08538906a9f8?w=300&h=200&fit=crop', 'Fashion', 250),
            ('Laptop Backpack', 'Premium laptop backpack with USB charging port', 89.99, 'https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=300&h=200&fit=crop', 'Fashion', 90)
        ]
        
        cursor.executemany('''
            INSERT INTO products (name, description, price, image, category, stock)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', sample_products)
    
    conn.commit()
    conn.close()

# Serve frontend files
@app.route('/')
def serve_frontend():
    """Serve the main frontend page"""
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_static_files(path):
    """Serve static frontend files"""
    return send_from_directory(app.static_folder, path)

@app.route('/api/products', methods=['GET'])
def get_products():
    """Get all products"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
        
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM products WHERE stock > 0')
    products = [dict(row) for row in cursor.fetchall()]
    
    # Don't close connection for in-memory DB
    if not USE_MEMORY_DB:
        conn.close()
    
    return jsonify(products)

@app.route('/api/products/<int:product_id>', methods=['GET'])
def get_product(product_id):
    """Get a specific product"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
        
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM products WHERE id = ?', (product_id,))
    product = cursor.fetchone()
    
    # Don't close connection for in-memory DB
    if not USE_MEMORY_DB:
        conn.close()
    
    if product:
        return jsonify(dict(product))
    else:
        return jsonify({'error': 'Product not found'}), 404

@app.route('/api/orders', methods=['POST'])
def create_order():
    """Create a new order"""
    try:
        data = request.json
        items = data.get('items', [])
        
        if not items:
            return jsonify({'error': 'No items in order'}), 400
        
        # Calculate total
        total = sum(item['price'] * item['quantity'] for item in items)
        
        conn = get_db_connection()
        if not conn:
            return jsonify({'error': 'Database connection failed'}), 500
            
        cursor = conn.cursor()
        
        # Insert order
        cursor.execute('''
            INSERT INTO orders (items, total, status)
            VALUES (?, ?, ?)
        ''', (json.dumps(items), total, 'confirmed'))
        
        order_id = cursor.lastrowid
        
        # Update product stock
        for item in items:
            cursor.execute('''
                UPDATE products 
                SET stock = stock - ? 
                WHERE id = ? AND stock >= ?
            ''', (item['quantity'], item['id'], item['quantity']))
            
            if cursor.rowcount == 0:
                conn.rollback()
                if not USE_MEMORY_DB:
                    conn.close()
                return jsonify({'error': f'Insufficient stock for product {item["name"]}'}), 400
        
        conn.commit()
        
        # Don't close connection for in-memory DB
        if not USE_MEMORY_DB:
            conn.close()
        
        return jsonify({
            'id': order_id,
            'total': total,
            'status': 'confirmed',
            'message': 'Order placed successfully'
        })
        
    except Exception as e:
        app.logger.error(f"Order creation error: {e}")
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/orders', methods=['GET'])
def get_orders():
    """Get all orders"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM orders ORDER BY created_at DESC')
    orders = []
    
    for row in cursor.fetchall():
        order = dict(row)
        order['items'] = json.loads(order['items'])
        orders.append(order)
    
    # Don't close connection for in-memory DB
    if not USE_MEMORY_DB:
        conn.close()
    
    return jsonify(orders)

@app.route('/api/orders/<int:order_id>', methods=['GET'])
def get_order(order_id):
    """Get a specific order"""
    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500
    
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM orders WHERE id = ?', (order_id,))
    order = cursor.fetchone()
    
    # Don't close connection for in-memory DB
    if not USE_MEMORY_DB:
        conn.close()
    
    if order:
        order_dict = dict(order)
        order_dict['items'] = json.loads(order_dict['items'])
        return jsonify(order_dict)
    else:
        return jsonify({'error': 'Order not found'}), 404

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    db_status = 'connected' if get_db_connection() else 'disconnected'
    db_type = 'in-memory' if USE_MEMORY_DB else 'file-based'
    
    return jsonify({
        'status': 'healthy', 
        'timestamp': datetime.now().isoformat(),
        'database': db_status,
        'database_type': db_type
    })

# Error handlers for Azure
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Initialize database
    init_db()
    
    # Get port from environment (Azure sets this)
    port = int(os.environ.get('PORT', 5000))
    debug_mode = os.environ.get('FLASK_ENV') == 'development'
    
    # Run the application
    app.run(debug=debug_mode, host='0.0.0.0', port=port)
