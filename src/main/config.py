import os
from dotenv import load_dotenv

load_dotenv()
print("load_dotenv()")

class Config:

    __instance = None

    SALT = os.getenv('SALT')
    REDIS_HOST = os.getenv('REDIS_HOST')
    REDIS_PORT = int(os.getenv('REDIS_PORT'))
    API_URL = os.getenv('API_URL')
    TTL_SECONDS = int(os.getenv('TTL_SECONDS'))

    def __new__(cls, *args, **kwargs):
        if cls.__instance is None:
            cls.__instance = super().__new__(cls)
        return cls.__instance


