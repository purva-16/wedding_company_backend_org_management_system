from datetime import datetime
from typing import Dict, Optional
import secrets

class Organization:
    """
    Organization model (represents a company/tenant)
    
     This is like a company profile that contains:
    - Company name
    - Unique ID (like a registration number)
    - Database collection name (their data folder)
    - Creation date
    - Status (active/inactive)
    """
    
    def __init__(
        self,
        organization_name: str,
        organization_id: str = None,
        collection_name: str = None,
        status: str = "active",
        created_at: datetime = None,
        updated_at: datetime = None,
        metadata: Dict = None,
        _id: str = None
    ):
        self.organization_name = organization_name
        self.organization_id = organization_id or self._generate_org_id(organization_name)
        self.collection_name = collection_name or self.organization_id
        self.status = status
        self.created_at = created_at or datetime.utcnow()
        self.updated_at = updated_at or datetime.utcnow()
        self.metadata = metadata or {}
        self._id = _id
    
    @staticmethod
    def _generate_org_id(org_name: str) -> str:
        """
        Generate unique organization ID
        
        Example: "acme_corp" → "org_acme_corp_a3f2b8c1"
        Why? To ensure uniqueness even if two companies have similar names
        """
        random_suffix = secrets.token_hex(4)  # 8 random characters
        return f"org_{org_name}_{random_suffix}"
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for MongoDB storage"""
        return {
            "organization_name": self.organization_name,
            "organization_id": self.organization_id,
            "collection_name": self.collection_name,
            "status": self.status,
            "created_at": self.created_at,
            "updated_at": self.updated_at,
            "metadata": self.metadata
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Organization':
        """Create Organization object from dictionary"""
        return cls(
            organization_name=data.get('organization_name'),
            organization_id=data.get('organization_id'),
            collection_name=data.get('collection_name'),
            status=data.get('status', 'active'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at'),
            metadata=data.get('metadata', {}),
            _id=str(data.get('_id')) if data.get('_id') else None
        )


class AdminUser:
    """
    Admin user model (represents organization administrator)
    
    Simple explanation: This is like an employee profile with:
    - Email (username)
    - Password (hashed for security)
    - Organization they belong to
    - Role (admin, superadmin, etc.)
    """
    
    def __init__(
        self,
        email: str,
        password_hash: str,
        organization_id: str,
        role: str = "admin",
        is_active: bool = True,
        created_at: datetime = None,
        last_login: datetime = None,
        _id: str = None
    ):
        self.email = email
        self.password_hash = password_hash
        self.organization_id = organization_id
        self.role = role
        self.is_active = is_active
        self.created_at = created_at or datetime.utcnow()
        self.last_login = last_login
        self._id = _id
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for MongoDB storage"""
        return {
            "email": self.email,
            "password_hash": self.password_hash,
            "organization_id": self.organization_id,
            "role": self.role,
            "is_active": self.is_active,
            "created_at": self.created_at,
            "last_login": self.last_login
        }
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'AdminUser':
        """Create AdminUser object from dictionary"""
        return cls(
            email=data.get('email'),
            password_hash=data.get('password_hash'),
            organization_id=data.get('organization_id'),
            role=data.get('role', 'admin'),
            is_active=data.get('is_active', True),
            created_at=data.get('created_at'),
            last_login=data.get('last_login'),
            _id=str(data.get('_id')) if data.get('_id') else None
        )