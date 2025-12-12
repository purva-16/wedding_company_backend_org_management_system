from django.test import TestCase, Client
from apps.core.database import mongodb
import json

class OrganizationTestCase(TestCase):
    """
    Basic tests for organization endpoints
    
    Simple explanation: Like quality control - checking if everything works
    """
    
    def setUp(self):
        """Run before each test - clean slate"""
        self.client = Client()
        # Clear test data
        mongodb.get_database().organizations.delete_many({})
        mongodb.get_database().admin_users.delete_many({})
    
    def test_create_organization(self):
        """Test creating a new organization"""
        response = self.client.post(
            '/org/create',
            data=json.dumps({
                "organization_name": "test_org",
                "email": "admin@test.com",
                "password": "Test1234!"
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 201)
        self.assertIn('organization', response.json())
    
    def test_get_organization(self):
        """Test getting organization details"""
        # First create an org
        self.client.post(
            '/org/create',
            data=json.dumps({
                "organization_name": "test_org",
                "email": "admin@test.com",
                "password": "Test1234!"
            }),
            content_type='application/json'
        )
        
        # Then get it
        response = self.client.get('/org/get?organization_name=test_org')
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()['organization_name'], 'test_org')
    
    def test_login(self):
        """Test admin login"""
        # Create org first
        self.client.post(
            '/org/create',
            data=json.dumps({
                "organization_name": "test_org",
                "email": "admin@test.com",
                "password": "Test1234!"
            }),
            content_type='application/json'
        )
        
        # Login
        response = self.client.post(
            '/admin/login',
            data=json.dumps({
                "email": "admin@test.com",
                "password": "Test1234!"
            }),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertIn('access_token', response.json())

# Run tests: python manage.py test