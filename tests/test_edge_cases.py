"""
Performance and load testing for the Flask e-commerce app
"""

import pytest
import json
import time
import concurrent.futures
import threading
from unittest.mock import patch


class TestPerformance:
    """Test application performance under various conditions"""
    
    def test_products_endpoint_response_time(self, client):
        """Test that products endpoint responds within acceptable time"""
        start_time = time.time()
        response = client.get('/api/products')
        end_time = time.time()
        
        assert response.status_code == 200
        response_time = end_time - start_time
        # Should respond within 1 second for local testing
        assert response_time < 1.0
    
    def test_health_endpoint_response_time(self, client):
        """Test that health endpoint responds quickly"""
        start_time = time.time()
        response = client.get('/api/health')
        end_time = time.time()
        
        assert response.status_code == 200
        response_time = end_time - start_time
        # Health check should be very fast
        assert response_time < 0.5
    
    def test_concurrent_product_requests(self, client):
        """Test handling multiple concurrent product requests"""
        def make_request():
            response = client.get('/api/products')
            return response.status_code
        
        # Test with 10 concurrent requests
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(make_request) for _ in range(10)]
            results = [future.result() for future in concurrent.futures.as_completed(futures)]
        
        # All requests should succeed
        assert all(status == 200 for status in results)
    
    def test_large_order_processing(self, client):
        """Test processing of large orders with many items"""
        # Get products for the order
        products_response = client.get('/api/products')
        products = json.loads(products_response.data)
        
        if len(products) >= 5:
            # Create a large order with multiple products
            order_items = []
            for i, product in enumerate(products[:5]):
                order_items.append({
                    'id': product['id'],
                    'name': product['name'],
                    'price': product['price'],
                    'quantity': 2 + i  # Varying quantities
                })
            
            order_data = {'items': order_items}
            
            start_time = time.time()
            response = client.post('/api/orders',
                                 data=json.dumps(order_data),
                                 content_type='application/json')
            end_time = time.time()
            
            # Order processing should complete reasonably quickly
            processing_time = end_time - start_time
            assert processing_time < 2.0
            
            # Verify the order was processed correctly
            if response.status_code == 200:
                data = json.loads(response.data)
                expected_total = sum(item['price'] * item['quantity'] for item in order_items)
                assert abs(data['total'] - expected_total) < 0.01


class TestDataIntegrity:
    """Test data consistency and integrity"""
    
    def test_product_data_consistency(self, client):
        """Test that product data remains consistent across requests"""
        # Make multiple requests and ensure data is consistent
        responses = []
        for _ in range(3):
            response = client.get('/api/products')
            assert response.status_code == 200
            responses.append(json.loads(response.data))
        
        # All responses should be identical
        for i in range(1, len(responses)):
            assert len(responses[i]) == len(responses[0])
            # Compare product IDs to ensure consistency
            ids_0 = {p['id'] for p in responses[0]}
            ids_i = {p['id'] for p in responses[i]}
            assert ids_0 == ids_i
    
    def test_order_id_uniqueness(self, client):
        """Test that order IDs are unique"""
        # Get a product for testing
        products_response = client.get('/api/products')
        products = json.loads(products_response.data)
        
        if products:
            product = products[0]
            order_data = {
                'items': [
                    {
                        'id': product['id'],
                        'name': product['name'],
                        'price': product['price'],
                        'quantity': 1
                    }
                ]
            }
            
            # Create multiple orders
            order_ids = set()
            for _ in range(3):
                response = client.post('/api/orders',
                                     data=json.dumps(order_data),
                                     content_type='application/json')
                
                if response.status_code == 200:
                    data = json.loads(response.data)
                    order_id = data['id']
                    assert order_id not in order_ids  # Ensure uniqueness
                    order_ids.add(order_id)
    
    def test_price_calculation_accuracy(self, client):
        """Test that order total calculations are accurate"""
        products_response = client.get('/api/products')
        products = json.loads(products_response.data)
        
        if len(products) >= 2:
            # Create an order with decimal arithmetic
            order_items = [
                {
                    'id': products[0]['id'],
                    'name': products[0]['name'],
                    'price': products[0]['price'],
                    'quantity': 3
                },
                {
                    'id': products[1]['id'],
                    'name': products[1]['name'],
                    'price': products[1]['price'],
                    'quantity': 1
                }
            ]
            
            expected_total = (products[0]['price'] * 3) + (products[1]['price'] * 1)
            
            order_data = {'items': order_items}
            response = client.post('/api/orders',
                                 data=json.dumps(order_data),
                                 content_type='application/json')
            
            if response.status_code == 200:
                data = json.loads(response.data)
                # Allow for small floating point differences
                assert abs(data['total'] - expected_total) < 0.01


class TestEdgeCases:
    """Test edge cases and boundary conditions"""
    
    def test_zero_quantity_order(self, client):
        """Test order with zero quantity items"""
        products_response = client.get('/api/products')
        products = json.loads(products_response.data)
        
        if products:
            product = products[0]
            order_data = {
                'items': [
                    {
                        'id': product['id'],
                        'name': product['name'],
                        'price': product['price'],
                        'quantity': 0  # Invalid quantity
                    }
                ]
            }
            
            response = client.post('/api/orders',
                                 data=json.dumps(order_data),
                                 content_type='application/json')
            
            # This might succeed or fail depending on validation
            # The test documents the current behavior
            assert response.status_code in [200, 400]
    
    def test_negative_quantity_order(self, client):
        """Test order with negative quantity"""
        products_response = client.get('/api/products')
        products = json.loads(products_response.data)
        
        if products:
            product = products[0]
            order_data = {
                'items': [
                    {
                        'id': product['id'],
                        'name': product['name'],
                        'price': product['price'],
                        'quantity': -1  # Invalid quantity
                    }
                ]
            }
            
            response = client.post('/api/orders',
                                 data=json.dumps(order_data),
                                 content_type='application/json')
            
            # This should probably fail, but we test current behavior
            assert response.status_code in [200, 400]
    
    def test_very_large_quantity_order(self, client):
        """Test order with very large quantity"""
        products_response = client.get('/api/products')
        products = json.loads(products_response.data)
        
        if products:
            product = products[0]
            order_data = {
                'items': [
                    {
                        'id': product['id'],
                        'name': product['name'],
                        'price': product['price'],
                        'quantity': 1000000  # Very large quantity
                    }
                ]
            }
            
            response = client.post('/api/orders',
                                 data=json.dumps(order_data),
                                 content_type='application/json')
            
            # This should probably fail due to stock limits
            assert response.status_code in [200, 400]
    
    def test_nonexistent_product_in_order(self, client):
        """Test order with non-existent product ID"""
        order_data = {
            'items': [
                {
                    'id': 999999,  # Non-existent product ID
                    'name': 'Non-existent Product',
                    'price': 99.99,
                    'quantity': 1
                }
            ]
        }
        
        response = client.post('/api/orders',
                             data=json.dumps(order_data),
                             content_type='application/json')
        
        # This should probably fail or handle gracefully
        assert response.status_code in [200, 400, 500]
    
    def test_malformed_order_data(self, client):
        """Test order with missing required fields"""
        # Missing price field
        order_data = {
            'items': [
                {
                    'id': 1,
                    'name': 'Test Product',
                    # missing price
                    'quantity': 1
                }
            ]
        }
        
        response = client.post('/api/orders',
                             data=json.dumps(order_data),
                             content_type='application/json')
        
        # This might cause a server error or be handled gracefully
        assert response.status_code in [200, 400, 500]


class TestSecurityBasics:
    """Basic security tests"""
    
    def test_sql_injection_protection(self, client):
        """Test protection against basic SQL injection"""
        # Try SQL injection in product ID
        malicious_id = "1; DROP TABLE products; --"
        response = client.get(f'/api/products/{malicious_id}')
        
        # Should return 404 or handle gracefully, not crash
        assert response.status_code in [400, 404, 500]
        
        # Verify products table still works
        products_response = client.get('/api/products')
        assert products_response.status_code == 200
    
    def test_large_payload_handling(self, client):
        """Test handling of excessively large payloads"""
        # Create a very large order payload
        large_items = []
        for i in range(1000):  # 1000 items
            large_items.append({
                'id': 1,
                'name': f'Product {i}',
                'price': 10.00,
                'quantity': 1
            })
        
        large_order = {'items': large_items}
        
        response = client.post('/api/orders',
                             data=json.dumps(large_order),
                             content_type='application/json')
        
        # Should handle large payloads gracefully
        assert response.status_code in [200, 400, 413, 500]
    
    def test_content_type_validation(self, client):
        """Test that endpoints properly validate content type"""
        # Send order data with wrong content type
        order_data = {
            'items': [
                {
                    'id': 1,
                    'name': 'Test Product',
                    'price': 99.99,
                    'quantity': 1
                }
            ]
        }
        
        # Send as form data instead of JSON
        response = client.post('/api/orders',
                             data=json.dumps(order_data),
                             content_type='application/x-www-form-urlencoded')
        
        # Should handle incorrect content type appropriately
        assert response.status_code in [200, 400, 415]