from datetime import datetime
from typing import Optional, Dict, Any
from bson import ObjectId
from pymongo.errors import DuplicateKeyError
from app.utils.security import SecurityUtils
from app.core.database import get_sync_database
import re

class OrganizationService:
    
    def __init__(self):
        self.security = SecurityUtils()
    
    def _generate_collection_name(self, org_name: str) -> str:
        """Generate collection name from organization name"""
        # Remove special characters and convert to lowercase
        clean_name = re.sub(r'[^a-zA-Z0-9_]', '_', org_name.lower())
        return f"org_{clean_name}"
    
    async def create_organization(
        self, 
        organization_name: str, 
        email: str, 
        password: str
    ) -> Dict[str, Any]:
        """Create a new organization"""
        db = get_sync_database()
        
        # Check if organization already exists
        existing_org = db.organizations.find_one({
            "organization_name": organization_name
        })
        
        if existing_org:
            raise ValueError(f"Organization '{organization_name}' already exists")
        
        # Check if admin email already exists
        existing_email = db.organizations.find_one({
            "admin_email": email
        })
        
        if existing_email:
            raise ValueError(f"Admin email '{email}' is already registered")
        
        # Generate collection name
        collection_name = self._generate_collection_name(organization_name)
        
        # Hash password
        hashed_password = self.security.get_password_hash(password)
        
        # Create organization document
        organization_doc = {
            "organization_name": organization_name,
            "collection_name": collection_name,
            "admin_email": email,
            "admin_password": hashed_password,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "is_active": True
        }
        
        # Insert into master database
        result = db.organizations.insert_one(organization_doc)
        
        # Create dynamic collection for the organization
        org_collection = db[collection_name]
        
        # Initialize collection with a schema document (optional)
        org_collection.insert_one({
            "schema_version": "1.0",
            "initialized_at": datetime.utcnow(),
            "organization_id": str(result.inserted_id)
        })
        
        # Create indexes
        db.organizations.create_index("organization_name", unique=True)
        db.organizations.create_index("admin_email", unique=True)
        
        return {
            "id": str(result.inserted_id),
            "organization_name": organization_name,
            "collection_name": collection_name,
            "admin_email": email,
            "created_at": organization_doc["created_at"],
            "updated_at": organization_doc["updated_at"]
        }
    
    async def get_organization(self, organization_name: str) -> Optional[Dict[str, Any]]:
        """Get organization by name"""
        db = get_sync_database()
        
        org = db.organizations.find_one({
            "organization_name": organization_name
        })
        
        if not org:
            return None
        
        return {
            "id": str(org["_id"]),
            "organization_name": org["organization_name"],
            "collection_name": org["collection_name"],
            "admin_email": org["admin_email"],
            "created_at": org["created_at"],
            "updated_at": org["updated_at"],
            "is_active": org.get("is_active", True)
        }
    
    async def update_organization(
        self,
        old_org_name: str,
        new_org_name: str,
        email: str,
        password: str
    ) -> Dict[str, Any]:
        """Update organization details"""
        db = get_sync_database()
        
        # Find existing organization
        existing_org = db.organizations.find_one({
            "organization_name": old_org_name
        })
        
        if not existing_org:
            raise ValueError(f"Organization '{old_org_name}' not found")
        
        # Check if new name already exists (if name is being changed)
        if old_org_name != new_org_name:
            name_exists = db.organizations.find_one({
                "organization_name": new_org_name
            })
            if name_exists:
                raise ValueError(f"Organization '{new_org_name}' already exists")
        
        # Generate new collection name
        new_collection_name = self._generate_collection_name(new_org_name)
        old_collection_name = existing_org["collection_name"]
        
        # Hash new password
        hashed_password = self.security.get_password_hash(password)
        
        # If collection name changes, migrate data
        if old_collection_name != new_collection_name:
            old_collection = db[old_collection_name]
            new_collection = db[new_collection_name]
            
            # Copy all documents from old to new collection
            documents = list(old_collection.find())
            if documents:
                new_collection.insert_many(documents)
            
            # Drop old collection
            db.drop_collection(old_collection_name)
        
        # Update organization document
        update_data = {
            "organization_name": new_org_name,
            "collection_name": new_collection_name,
            "admin_email": email,
            "admin_password": hashed_password,
            "updated_at": datetime.utcnow()
        }
        
        db.organizations.update_one(
            {"_id": existing_org["_id"]},
            {"$set": update_data}
        )
        
        return {
            "id": str(existing_org["_id"]),
            "organization_name": new_org_name,
            "collection_name": new_collection_name,
            "admin_email": email,
            "created_at": existing_org["created_at"],
            "updated_at": update_data["updated_at"]
        }
    
    async def delete_organization(
        self,
        organization_name: str,
        requesting_email: str
    ) -> bool:
        """Delete organization (only by authenticated admin)"""
        db = get_sync_database()
        
        # Find organization
        org = db.organizations.find_one({
            "organization_name": organization_name
        })
        
        if not org:
            raise ValueError(f"Organization '{organization_name}' not found")
        
        # Verify requesting user is the admin
        if org["admin_email"] != requesting_email:
            raise PermissionError("Only organization admin can delete the organization")
        
        # Drop the organization's collection
        db.drop_collection(org["collection_name"])
        
        # Delete organization document
        db.organizations.delete_one({"_id": org["_id"]})
        
        return True
    
    async def authenticate_admin(self, email: str, password: str) -> Optional[Dict[str, Any]]:
        """Authenticate admin and return organization details"""
        db = get_sync_database()
        
        # Find organization by admin email
        org = db.organizations.find_one({"admin_email": email})
        
        if not org:
            return None
        
        # Verify password
        if not self.security.verify_password(password, org["admin_password"]):
            return None
        
        return {
            "id": str(org["_id"]),
            "organization_name": org["organization_name"],
            "admin_email": org["admin_email"],
            "collection_name": org["collection_name"]
        }