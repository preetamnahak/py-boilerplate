
import structlog
import sys
from pymongo import MongoClient

class MongoConnection(object):
    _instance = None

    def __new__(cls, configuration=None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            if configuration == None:
                structlog.get_logger().error("configuration is None, exiting application")
                sys.exit(3)
            cls._instance.config = configuration
            
            """ Setting up the mongo global connection """

            connection = MongoClient(
                host=configuration["database"]["mongo"]["host"],
                port=int(configuration["database"]["mongo"]["port"]),
                username=configuration["database"]["mongo"]["user"],
                password=configuration["database"]["mongo"]["password"]
            )
            
            cls._instance.database = connection.get_database(configuration["database"]["mongo"]["dbname"])    
        
        return cls._instance
    
    @classmethod
    def get_database(cls):
        """Get the MongoDB database instance."""
        if cls._instance is None:
            return None
        return cls._instance.database
    
    @classmethod
    def get_collection(cls, collection_name: str):
        """Get a MongoDB collection by name."""
        db = cls.get_database()
        if db is None:
            return None
        return db[collection_name]