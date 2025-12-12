from pymongo import MongoClient

try:
    client = MongoClient('mongodb://localhost:27017/')
    db = client.master_db
    print("✅ MongoDB connection successful!")
    print(f"Database: {db.name}")
    client.close()
except Exception as e:
    print(f"❌ MongoDB connection failed: {e}")