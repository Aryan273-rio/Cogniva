from motor.motor_asyncio import AsyncIOMotorClient

from config import settings


client = AsyncIOMotorClient(settings.MONGO_URL, serverSelectionTimeoutMS=5000)
database = client[settings.DATABASE_NAME]

users_collection = database["users"]
documents_collection = database["documents"]
quizzes_collection = database["quizzes"]
quiz_attempts_collection = database["quiz_attempts"]
flashcards_collection = database["flashcards"]
chat_sessions_collection = database["chat_sessions"]


async def ensure_indexes():
    """Create indexes at startup. Unique indexes also prevent race-condition duplicates."""
    await users_collection.create_index("email", unique=True)
    await documents_collection.create_index([("user_id", 1), ("created_at", -1)])
    await quizzes_collection.create_index([("user_id", 1), ("document_id", 1)])
    await quiz_attempts_collection.create_index([("user_id", 1), ("document_id", 1), ("submitted_at", -1)])
    await flashcards_collection.create_index(
        [("user_id", 1), ("document_id", 1)], unique=True
    )
    await chat_sessions_collection.create_index(
        [("user_id", 1), ("document_id", 1), ("updated_at", -1)]
    )