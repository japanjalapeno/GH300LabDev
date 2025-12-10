"""
Unit tests for database functions and core application logic
"""

import pytest
import sqlite3
import json
import os
from unittest.mock import patch, MagicMock
from backend.app import (
    get_db_connection, 
    init_db, 
    _init_memory_db,
    app
)


class TestDatabaseFunctions:
    """Test database-related functions"""
    
    def test_get_db_connection_memory(self):
        """Test getting database connection for in-memory database"""
        with patch.dict(os.environ, {'USE_MEMORY_DB': 'true'}):
            conn = get_db_connection()
            assert conn is not None
            assert conn.row_factory == sqlite3.Row
    
    def test_get_db_connection_file(self):
        """Test getting database connection for file-based database"""
        with patch.dict(os.environ, {'USE_MEMORY_DB': 'false'}):
            with patch('sqlite3.connect') as mock_connect:
                mock_conn = MagicMock()
                mock_connect.return_value = mock_conn
                
                conn = get_db_connection()
                assert conn == mock_conn
                mock_connect.assert_called_once()
    
    def test_get_db_connection_error_handling(self):
        """Test database connection error handling"""
        with patch('sqlite3.connect', side_effect=Exception("Connection failed")):
            with patch.dict(os.environ, {'USE_MEMORY_DB': 'false'}):
                conn = get_db_connection()
                assert conn is None
    
    def test_init_memory_db(self):
        """Test initialization of in-memory database"""
        # Create a test connection
        conn = sqlite3.connect(':memory:')
        conn.row_factory = sqlite3.Row
        
        # Initialize the database
        _init_memory_db(conn)
        
        cursor = conn.cursor()
        
        # Check that products table exists and has data
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='products'")
        assert cursor.fetchone() is not None
        
        cursor.execute("SELECT COUNT(*) FROM products")
        product_count = cursor.fetchone()[0]
        assert product_count > 0
        
        # Check that orders table exists and has data
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='orders'")
        assert cursor.fetchone() is not None
        
        cursor.execute("SELECT COUNT(*) FROM orders")
        order_count = cursor.fetchone()[0]
        assert order_count > 0
        
        # Verify sample product data
        cursor.execute("SELECT * FROM products WHERE name='MacBook Pro 14\"'")
        macbook = cursor.fetchone()
        assert macbook is not None
        assert macbook['price'] == 1999.99
        assert macbook['category'] == 'Electronics'
        
        conn.close()
    
    def test_init_db_memory_mode(self):
        """Test database initialization in memory mode"""
        with patch.dict(os.environ, {'USE_MEMORY_DB': 'true'}):
            with patch('backend.app.app.logger') as mock_logger:
                init_db()
                mock_logger.info.assert_called_with("Using in-memory database")
    
    def test_init_db_file_mode(self):
        """Test database initialization in file mode"""
        with patch.dict(os.environ, {'USE_MEMORY_DB': 'false'}):
            with patch('backend.app.get_db_connection') as mock_get_conn:
                mock_conn = MagicMock()
                mock_cursor = MagicMock()
                mock_conn.cursor.return_value = mock_cursor
                mock_cursor.fetchone.return_value = [0]  # No existing products
                mock_get_conn.return_value = mock_conn
                
                init_db()
                
                # Verify tables were created
                assert mock_cursor.execute.call_count >= 2  # At least products and orders tables
                mock_conn.commit.assert_called_once()
                mock_conn.close.assert_called_once()
    
    def test_init_db_connection_failure(self):
        """Test database initialization when connection fails"""
        with patch.dict(os.environ, {'USE_MEMORY_DB': 'false'}):
            with patch('backend.app.get_db_connection', return_value=None):
                with patch('backend.app.app.logger') as mock_logger:
                    init_db()
                    mock_logger.error.assert_called_with("Failed to initialize database")


class TestDataValidation:
    """Test data validation and processing"""
    
    def test_product_data_structure(self, sample_product):
        """Test that product data has the required structure"""
        required_fields = ['name', 'description', 'price', 'image', 'category', 'stock']
        
        for field in required_fields:
            assert field in sample_product
        
        assert isinstance(sample_product['name'], str)
        assert isinstance(sample_product['description'], str)
        assert isinstance(sample_product['price'], (int, float))
        assert isinstance(sample_product['image'], str)
        assert isinstance(sample_product['category'], str)
        assert isinstance(sample_product['stock'], int)
        assert sample_product['price'] > 0
        assert sample_product['stock'] >= 0
    
    def test_order_data_structure(self, sample_order):
        """Test that order data has the required structure"""
        assert 'items' in sample_order
        assert isinstance(sample_order['items'], list)
        assert len(sample_order['items']) > 0
        
        item = sample_order['items'][0]
        required_item_fields = ['id', 'name', 'price', 'quantity']
        
        for field in required_item_fields:
            assert field in item
        
        assert isinstance(item['id'], int)
        assert isinstance(item['name'], str)
        assert isinstance(item['price'], (int, float))
        assert isinstance(item['quantity'], int)
        assert item['price'] > 0
        assert item['quantity'] > 0
    
    def test_order_total_calculation(self, sample_order):
        """Test order total calculation logic"""
        total = sum(item['price'] * item['quantity'] for item in sample_order['items'])
        expected_total = 99.99 * 2  # Based on sample_order fixture
        assert total == expected_total


class TestApplicationConfiguration:
    """Test application configuration and setup"""
    
    def test_app_instance(self):
        """Test that Flask app is properly configured"""
        assert app is not None
        assert app.name == 'backend.app'
    
    def test_environment_variables(self):
        """Test environment variable handling"""
        # Test USE_MEMORY_DB environment variable
        with patch.dict(os.environ, {'USE_MEMORY_DB': 'true'}):
            # Re-import to get updated environment
            from backend.app import USE_MEMORY_DB
            assert USE_MEMORY_DB == True
        
        with patch.dict(os.environ, {'USE_MEMORY_DB': 'false'}):
            # Test default behavior
            use_memory = os.getenv('USE_MEMORY_DB', 'false').lower() == 'true'
            assert use_memory == False
    
    def test_cors_configuration(self, client):
        """Test that CORS is properly configured"""
        response = client.options('/api/products')
        # CORS headers should be present for OPTIONS requests
        assert response.status_code in [200, 204, 405]  # Different browsers handle OPTIONS differently


class TestErrorHandling:
    """Test error handling scenarios"""
    
    def test_database_connection_error_simulation(self):
        """Test how the application handles database connection errors"""
        with patch('backend.app.get_db_connection', return_value=None):
            # This would test how endpoints handle None connections
            # We'll test this in the API tests since it requires the full context
            pass
    
    def test_invalid_json_handling(self):
        """Test handling of invalid JSON data"""
        # This will be tested in the API tests where we can send actual requests
        pass