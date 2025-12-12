from motor.motor_asyncio import AsyncIOMotorClient
from pymongo import MongoClient
from app.core.config import settings
from typing import Optional

class Database:
    client: Optional[AsyncIOMotorClient] = None
    sync_client: Optional[MongoClient] = None

db = Database()

async def get_database():
    return db.client[settings.MASTER_DB_NAME]

async def connect_to_mongo():
    """Connect to MongoDB on startup"""
    db.client = AsyncIOMotorClient(settings.MONGODB_URL)
    db.sync_client = MongoClient(settings.MONGODB_URL)
    print("✅ Connected to MongoDB")

async def close_mongo_connection():
    """Close MongoDB connection on shutdown"""
    if db.client:
        db.client.close()
    if db.sync_client:
        db.sync_client.close()
    print("❌ Closed MongoDB connection")

def get_sync_database():
    """Get synchronous database client"""
    return db.sync_client[settings.MASTER_DB_NAME]