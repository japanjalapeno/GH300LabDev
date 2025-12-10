"""
Pytest configuration file with fixtures for testing the e-commerce Flask app
"""

import pytest
import os
import sys
import tempfile
import sqlite3
from unittest.mock import patch

# Add the parent directory to sys.path to import backend modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app import app, init_db, get_db_connection


@pytest.fixture
def client():
    """Create a test client for the Flask application"""
    app.config['TESTING'] = True
    app.config['WTF_CSRF_ENABLED'] = False
    
    # Use in-memory database for testing
    with patch.dict(os.environ, {'USE_MEMORY_DB': 'true'}):
        with app.test_client() as client:
            with app.app_context():
                init_db()
                yield client


@pytest.fixture
def app_context():
    """Create application context for testing"""
    with app.app_context():
        yield app


@pytest.fixture
def test_db():
    """Create a temporary database for testing"""
    db_fd, app.config['DATABASE'] = tempfile.mkstemp()
    app.config['TESTING'] = True
    
    with app.app_context():
        init_db()
        yield app.config['DATABASE']
    
    os.close(db_fd)
    os.unlink(app.config['DATABASE'])


@pytest.fixture
def sample_product():
    """Sample product data for testing"""
    return {
        'name': 'Test Product',
        'description': 'A test product description',
        'price': 99.99,
        'image': 'https://example.com/test-image.jpg',
        'category': 'Test',
        'stock': 10
    }


@pytest.fixture
def sample_order():
    """Sample order data for testing"""
    return {
        'items': [
            {
                'id': 1,
                'name': 'Test Product',
                'price': 99.99,
                'quantity': 2
            }
        ]
    }


@pytest.fixture
def sample_products_list():
    """Sample list of products for testing"""
    return [
        {
            'id': 1,
            'name': 'MacBook Pro 14"',
            'description': 'Apple MacBook Pro 14-inch with M2 chip',
            'price': 1999.99,
            'image': 'https://example.com/macbook.jpg',
            'category': 'Electronics',
            'stock': 15
        },
        {
            'id': 2,
            'name': 'Sony WH-1000XM5',
            'description': 'Premium wireless noise-canceling headphones',
            'price': 399.99,
            'image': 'https://example.com/sony-headphones.jpg',
            'category': 'Audio',
            'stock': 60
        }
    ]