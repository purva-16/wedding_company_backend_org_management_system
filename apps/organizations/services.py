from typing import Dict
from apps.organizations.repositories import OrganizationRepository, AdminUserRepository
from apps.organizations.models import Organization, AdminUser
from apps.core.security import SecurityService
from apps.core.database import mongodb
from datetime import datetime
from rest_framework.exceptions import ValidationError, PermissionDenied, NotFound

class OrganizationService:
    """
    Contains all business logic for organization operations
    
    Simple explanation: This is like a manager who:
    - Makes decisions about what can and cannot be done
    - Coordinates between different departments (repositories)
    - Enforces business rules
    - Handles complex operations that involve multiple steps
    
    Why separate from repositories?
    - Repositories just talk to database
    - Services handle complex logic and coordinate multiple operations
    """
    
    def __init__(self):
        self.org_repo = OrganizationRepository()
        self.admin_repo = AdminUserRepository()
        self.security = SecurityService()
    
    def create_organization(
        self,
        organization_name: str,
        email: str,
        password: str
    ) -> Dict:
        """
        Create new organization with admin user
        
        Steps:
        1. Check if organization name already exists
        2. Check if email already exists
        3. Create organization record
        4. Create dynamic MongoDB collection for organization
        5. Create admin user
        6. Return success response
        
        This is like opening a new branch office:
        - Check if branch name is available
        - Check if manager email is not already used
        - Register the branch
        - Set up the branch office
        - Assign the manager
        """
        
        # Step 1: Validate organization doesn't exist
        if self.org_repo.exists(organization_name):
            raise ValidationError({
                "organization_name": "Organization with this name already exists"
            })
        
        # Step 2: Validate email doesn't exist
        if self.admin_repo.exists(email):
            raise ValidationError({
                "email": "Email already registered"
            })
        
        # Step 3: Create organization
        organization = Organization(organization_name=organization_name)
        organization = self.org_repo.create(organization)
        
        # Step 4: Create dynamic collection for this organization
        self._create_organization_collection(organization.collection_name)
        
        # Step 5: Create admin user
        password_hash = self.security.get_password_hash(password)
        admin_user = AdminUser(
            email=email,
            password_hash=password_hash,
            organization_id=organization.organization_id,
            role="admin"
        )
        self.admin_repo.create(admin_user)
        
        # Step 6: Return response
        return {
            "message": "Organization created successfully",
            "organization": {
                "organization_name": organization.organization_name,
                "organization_id": organization.organization_id,
                "collection_name": organization.collection_name,
                "created_at": organization.created_at.isoformat(),
                "status": organization.status
            },
            "admin": {
                "email": email,
                "role": "admin"
            }
        }
    
    def _create_organization_collection(self, collection_name: str):
        """
        Create dynamic MongoDB collection for organization
        
        Why create a separate collection?
        - Data isolation (Company A can't see Company B's data)
        - Independent scaling (Can move big companies to separate servers)
        - Compliance (Some countries require data to be stored separately)
        
        What happens here:
        1. Get the collection (MongoDB creates it automatically)
        2. Insert an initialization document
        3. Create indexes for fast searching
        """
        
        collection = mongodb.get_collection(collection_name)
        
        # Initialize collection with a document
        # (MongoDB creates collection on first insert)
        collection.insert_one({
            "_initialized": True,
            "created_at": datetime.utcnow(),
            "description": f"Organization data collection for {collection_name}"
        })
        
        # Create indexes for better query performance
        collection.create_index([("created_at", 1)])  # 1 = ascending
        collection.create_index([("resource_type", 1)])
        collection.create_index([("created_by", 1)])
        
        print(f"✅ Created collection: {collection_name}")
    
    def get_organization(self, organization_name: str) -> Dict:
        """
        Get organization details
        
        Simple lookup - like checking a company directory
        """
        
        organization = self.org_repo.find_by_name(organization_name)
        
        if not organization:
            raise NotFound("Organization not found")
        
        return {
            "organization_name": organization.organization_name,
            "organization_id": organization.organization_id,
            "collection_name": organization.collection_name,
            "status": organization.status,
            "created_at": organization.created_at.isoformat(),
            "updated_at": organization.updated_at.isoformat()
        }
    
    def update_organization(
        self,
        old_name: str,
        new_name: str,
        email: str,
        password: str,
        current_user_org_id: str
    ) -> Dict:
        """
        Update organization name and migrate data to new collection
        
        Why is this complex?
        1. Need to rename the organization
        2. Need to create new collection with new name
        3. Need to copy all data from old collection to new one
        4. Need to update all admin users
        5. Need to delete old collection
        
        This is like moving offices:
        - Check if new office name is available
        - Set up new office
        - Move all furniture and files
        - Update everyone's address
        - Close old office
        """
        
        # Step 1: Get existing organization
        organization = self.org_repo.find_by_name(old_name)
        if not organization:
            raise NotFound("Organization not found")
        
        # Step 2: Authorization check (only their own org)
        if organization.organization_id != current_user_org_id:
            raise PermissionDenied("You can only update your own organization")
        
        # Step 3: If name is changing, check new name availability
        if new_name != old_name:
            if self.org_repo.exists(new_name):
                raise ValidationError({
                    "organization_name": "Organization name already exists"
                })
        
        # Step 4: Generate new organization ID and collection name
        new_org = Organization(organization_name=new_name)
        new_org_id = new_org.organization_id
        new_collection_name = new_org.collection_name
        
        # Step 5: Create new collection
        self._create_organization_collection(new_collection_name)
        
        # Step 6: Migrate data from old collection to new
        self._migrate_collection_data(
            old_collection=organization.collection_name,
            new_collection=new_collection_name
        )
        
        # Step 7: Update organization record
        self.org_repo.update(old_name, {
            "organization_name": new_name,
            "organization_id": new_org_id,
            "collection_name": new_collection_name
        })
        
        # Step 8: Update all admin users' organization_id
        self.admin_repo.update_organization_id(
            old_org_id=organization.organization_id,
            new_org_id=new_org_id
        )
        
        # Step 9: Delete old collection
        old_collection = mongodb.get_collection(organization.collection_name)
        old_collection.drop()
        
        return {
            "message": "Organization updated successfully",
            "old_name": old_name,
            "new_name": new_name,
            "new_organization_id": new_org_id,
            "data_migrated": True
        }
    
    def _migrate_collection_data(self, old_collection: str, new_collection: str):
        """
        Copy all documents from old collection to new collection
        
        Like moving files from one folder to another
        """
        
        old_coll = mongodb.get_collection(old_collection)
        new_coll = mongodb.get_collection(new_collection)
        
        # Get all documents from old collection
        documents = list(old_coll.find())
        
        if documents:
            # Insert all documents into new collection
            new_coll.insert_many(documents)
            print(f"✅ Migrated {len(documents)} documents from {old_collection} to {new_collection}")
    
    def delete_organization(
        self,
        organization_name: str,
        current_user_org_id: str
    ) -> Dict:
        """
        Delete organization and all associated data
        
        Steps:
        1. Find organization
        2. Check permission (only delete own org)
        3. Delete organization's data collection
        4. Delete all admin users
        5. Delete organization record
        
        This is like closing a branch:
        - Verify you have authority
        - Clear out the office
        - Remove all employee records
        - Deregister the branch
        """
        
        # Step 1: Get organization
        organization = self.org_repo.find_by_name(organization_name)
        if not organization:
            raise NotFound("Organization not found")
        
        # Step 2: Authorization check
        if organization.organization_id != current_user_org_id:
            raise PermissionDenied("You can only delete your own organization")
        
        # Step 3: Delete organization's data collection
        collection = mongodb.get_collection(organization.collection_name)
        collection.drop()
        print(f"✅ Deleted collection: {organization.collection_name}")
        
        # Step 4: Delete all admin users for this organization
        deleted_users = self.admin_repo.delete_by_organization(organization.organization_id)
        print(f"✅ Deleted {deleted_users} admin users")
        
        # Step 5: Delete organization record
        self.org_repo.delete(organization_name)
        
        return {
            "message": "Organization deleted successfully",
            "organization_name": organization_name,
            "deleted_users": deleted_users
        }