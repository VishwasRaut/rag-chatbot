from pymongo import MongoClient
import os
from dotenv import load_dotenv

# Load environment variables from .env
load_dotenv()

# Connect to MongoDB
def get_mongo_client():
    mongo_uri = os.getenv("MONGO_URI")
    if not mongo_uri:
        raise ValueError("MONGO_URI not set in .env")
    return MongoClient(mongo_uri)

# Initialize client and database
client = get_mongo_client()
db = client["rag_db"]

# User collection
user_collection = db["users"]

# Vector collection
vector_collection = db["vectors"]

chat_history_collection = db["chat_history"]

feedback_collection = db["feedback"]



# ✅ Reusable function to get the vector collection
def get_vector_collection():
    return vector_collection

# ✅ (Optional) If you need a getter for user collection too
def get_user_collection():
    return user_collection
