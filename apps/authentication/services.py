from typing import Dict, Optional
from datetime import timedelta
from apps.organizations.repositories import AdminUserRepository, OrganizationRepository
from apps.core.security import SecurityService
from rest_framework.exceptions import AuthenticationFailed
from django.conf import settings

class AuthenticationService:
    """
    Handles all authentication logic
    
    Simple explanation: This is like a security checkpoint that:
    - Checks if credentials are valid
    - Issues access tokens (like entry passes)
    - Validates tokens on each request
    """
    
    def __init__(self):
        self.admin_repo = AdminUserRepository()
        self.org_repo = OrganizationRepository()
        self.security = SecurityService()
    
    def login(self, email: str, password: str) -> Dict:
        """
        Admin login - validate credentials and return JWT token
        
        Steps:
        1. Find user by email
        2. Check if user exists and is active
        3. Verify password
        4. Get organization details
        5. Create JWT token with user info
        6. Update last login time
        7. Return token and user info
        
        Like checking into a hotel:
        - Show ID (email)
        - Verify identity (password)
        - Get room key (JWT token)
        """
        
        # Step 1: Find admin user
        admin_user = self.admin_repo.find_by_email(email)
        
        # Step 2: Check if user exists
        if not admin_user:
            raise AuthenticationFailed("Invalid email or password")
        
        # Step 3: Check if user is active
        if not admin_user.is_active:
            raise AuthenticationFailed("Account is deactivated")
        
        # Step 4: Verify password
        if not self.security.verify_password(password, admin_user.password_hash):
            raise AuthenticationFailed("Invalid email or password")
        
        # Step 5: Get organization details
        organization = self.org_repo.find_by_id(admin_user.organization_id)
        if not organization:
            raise AuthenticationFailed("Organization not found")
        
        # Step 6: Create JWT token
        token_data = {
            "sub": admin_user.email,  # Subject (user identifier)
            "organization_id": admin_user.organization_id,
            "organization_name": organization.organization_name,
            "role": admin_user.role
        }
        
        access_token = self.security.create_access_token(
            data=token_data,
            expires_delta=timedelta(minutes=settings.JWT_EXPIRY_MINUTES)
        )
        
        # Step 7: Update last login timestamp
        self.admin_repo.update_last_login(email)
        
        # Step 8: Return response
        return {
            "message": "Login successful",
            "access_token": access_token,
            "token_type": "Bearer",
            "expires_in": settings.JWT_EXPIRY_MINUTES * 60,  # in seconds
            "user": {
                "email": admin_user.email,
                "role": admin_user.role,
                "organization_id": admin_user.organization_id,
                "organization_name": organization.organization_name
            }
        }
    
    def validate_token(self, token: str) -> Optional[Dict]:
        """
        Validate JWT token and return user data
        
        Used by middleware to check if user is authenticated
        
        Like a security guard checking your access card:
        - Is it valid?
        - Has it expired?
        - Who does it belong to?
        """
        
        # Decode token
        payload = self.security.decode_access_token(token)
        
        if not payload:
            return None
        
        # Extract user info from token
        email = payload.get("sub")
        organization_id = payload.get("organization_id")
        
        if not email or not organization_id:
            return None
        
        # Verify user still exists and is active
        admin_user = self.admin_repo.find_by_email(email)
        if not admin_user or not admin_user.is_active:
            return None
        
        return {
            "email": email,
            "organization_id": organization_id,
            "organization_name": payload.get("organization_name"),
            "role": payload.get("role")
        }