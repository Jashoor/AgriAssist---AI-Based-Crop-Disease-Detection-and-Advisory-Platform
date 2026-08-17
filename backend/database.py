import motor.motor_asyncio
import os
from dotenv import load_dotenv

load_dotenv()

MONGODB_URL = os.getenv("MONGODB_URL", "mongodb://localhost:27017")
DATABASE_NAME = os.getenv("DATABASE_NAME", "crop_disease_db")

client = motor.motor_asyncio.AsyncIOMotorClient(MONGODB_URL)
database = client[DATABASE_NAME]


def get_database():
    return database


async def create_indexes():
    """Create necessary indexes for collections."""
    await database["users"].create_index("email", unique=True)
    await database["predictions"].create_index("user_id")
    await database["predictions"].create_index("timestamp")
    print("Database indexes created successfully.")
