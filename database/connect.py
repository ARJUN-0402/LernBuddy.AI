from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "lernquest")

class Database:
    def __init__(self):
        self.client: AsyncIOMotorClient = None
        self.database = None

    async def connect(self):
        """Create database connection"""
        try:
            self.client = AsyncIOMotorClient(MONGODB_URL)
            self.database = self.client[DATABASE_NAME]

            # Test the connection
            await self.client.admin.command('ping')
            print(f"Connected to MongoDB: {DATABASE_NAME}")
            return self.database
        except Exception as e:
            print(f"Error connecting to MongoDB: {e}")
            raise

    async def disconnect(self):
        """Close database connection"""
        if self.client:
            self.client.close()
            print("Disconnected from MongoDB")

    def get_database(self):
        """Get database instance"""
        return self.database

# Global database instance
db_instance = Database()

async def get_database():
    """Dependency to get database instance"""
    if db_instance.database is None:
        await db_instance.connect()
    return db_instance.database

async def close_database_connection():
    """Close database connection"""
    await db_instance.disconnect()