
import structlog
import sys
import redis.asyncio as redis

class CacheConnection(object):
    _instance = None

    def __new__(cls, configuration=None):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            if configuration == None:
                structlog.get_logger().error("configuration is None, exiting application")
                sys.exit(3)
            cls._instance.config = configuration
            
            """ Setting up the redis global connection """

            connection = redis.Redis(
                host=configuration["redis"]["host"],
                port=int(configuration["redis"]["port"]),
                decode_responses=True
            )
            
            cls._instance.connection = connection
        
        return cls._instance
    
    @classmethod
    def get_connection(cls):
        """Get the Redis connection instance."""
        if cls._instance is None:
            return None
        return cls._instance.connection
