from typing import Optional, Dict, List
from apps.core.database import mongodb
from apps.organizations.models import Organization, AdminUser
from datetime import datetime

class OrganizationRepository:
    """
    Handles all database operations for organizations
    
    Simple explanation: This is like a filing clerk who:
    - Stores organization documents
    - Retrieves organization documents
    - Updates organization documents
    - Deletes organization documents
    
    Why separate this? Clean code - database logic separate from business logic
    """
    
    def __init__(self):
        self.collection = mongodb.get_collection('organizations')
    
    def find_by_name(self, organization_name: str) -> Optional[Organization]:
        """
        Find organization by name
        
        Example: find_by_name("acme_corp") → Organization object or None
        """
        doc = self.collection.find_one({"organization_name": organization_name})
        return Organization.from_dict(doc) if doc else None
    
    def find_by_id(self, organization_id: str) -> Optional[Organization]:
        """Find organization by ID"""
        doc = self.collection.find_one({"organization_id": organization_id})
        return Organization.from_dict(doc) if doc else None
    
    def create(self, organization: Organization) -> Organization:
        """
        Save new organization to database
        
        Example: create(org_object) → saved organization with _id
        """
        org_dict = organization.to_dict()
        result = self.collection.insert_one(org_dict)
        organization._id = str(result.inserted_id)
        return organization
    
    def update(self, organization_name: str, update_data: Dict) -> Optional[Organization]:
        """
        Update organization
        
        Example: update("acme_corp", {"status": "inactive"})
        """
        update_data['updated_at'] = datetime.utcnow()
        
        result = self.collection.find_one_and_update(
            {"organization_name": organization_name},
            {"$set": update_data},
            return_document=True  # Return updated document
        )
        
        return Organization.from_dict(result) if result else None
    
    def delete(self, organization_name: str) -> bool:
        """
        Delete organization
        
        Returns True if deleted, False if not found
        """
        result = self.collection.delete_one({"organization_name": organization_name})
        return result.deleted_count > 0
    
    def exists(self, organization_name: str) -> bool:
        """
        Check if organization exists
        
        Faster than find_by_name when you only need to check existence
        """
        return self.collection.count_documents({"organization_name": organization_name}) > 0


class AdminUserRepository:
    """
    Handles all database operations for admin users
    """
    
    def __init__(self):
        self.collection = mongodb.get_collection('admin_users')
    
    def find_by_email(self, email: str) -> Optional[AdminUser]:
        """Find admin user by email"""
        doc = self.collection.find_one({"email": email})
        return AdminUser.from_dict(doc) if doc else None
    
    def find_by_organization(self, organization_id: str) -> List[AdminUser]:
        """Find all admin users for an organization"""
        docs = self.collection.find({"organization_id": organization_id})
        return [AdminUser.from_dict(doc) for doc in docs]
    
    def create(self, admin_user: AdminUser) -> AdminUser:
        """Save new admin user"""
        user_dict = admin_user.to_dict()
        result = self.collection.insert_one(user_dict)
        admin_user._id = str(result.inserted_id)
        return admin_user
    
    def update_last_login(self, email: str) -> bool:
        """Update last login timestamp"""
        result = self.collection.update_one(
            {"email": email},
            {"$set": {"last_login": datetime.utcnow()}}
        )
        return result.modified_count > 0
    
    def update_organization_id(self, old_org_id: str, new_org_id: str) -> int:
        """
        Update organization_id for all users
        
        Used when organization is renamed
        Returns number of users updated
        """
        result = self.collection.update_many(
            {"organization_id": old_org_id},
            {"$set": {"organization_id": new_org_id}}
        )
        return result.modified_count
    
    def delete_by_organization(self, organization_id: str) -> int:
        """
        Delete all admin users for an organization
        
        Returns number of users deleted
        """
        result = self.collection.delete_many({"organization_id": organization_id})
        return result.deleted_count
    
    def exists(self, email: str) -> bool:
        """Check if email exists"""
        return self.collection.count_documents({"email": email}) > 0