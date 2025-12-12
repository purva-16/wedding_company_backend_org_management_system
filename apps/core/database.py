from django.conf import settings
from pymongo import MongoClient, ASCENDING

class MongoDBConnection:
    _instance = None
    _client = None
    _db = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if self._client is None:
            self.connect()

    def connect(self):
        """Connect to MongoDB using dedicated settings"""
        self._client = MongoClient(
            host=settings.MONGO_HOST,
            port=settings.MONGO_PORT,
            maxPoolSize=50,
            minPoolSize=10
        )
        self._db = self._client[settings.MONGO_DB_NAME]
        self._create_indexes()
        print("//Connected to MongoDB")

    def _create_indexes(self):
        self._db.organizations.create_index([("organization_name", ASCENDING)], unique=True, name="org_name_unique")
        self._db.organizations.create_index([("organization_id", ASCENDING)], unique=True, name="org_id_unique")
        self._db.admin_users.create_index([("email", ASCENDING)], unique=True, name="email_unique")
        self._db.admin_users.create_index([("organization_id", ASCENDING)], name="org_id_index")

    def get_database(self):
        return self._db

    def get_collection(self, collection_name):
        return self._db[collection_name]

    def close(self):
        if self._client:
            self._client.close()
            print("MongoDB connection closed")

# Global instance
mongodb = MongoDBConnection()
