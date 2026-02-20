import json
import pickle
from typing import Tuple

import redis


from src.main.config import Config


class RedisService:

    def __init__(self):
        config = Config()
        self.ttl = config.TTL_SECONDS
        self.rc = redis.Redis(host=config.REDIS_HOST, port=config.REDIS_PORT, decode_responses=True)

    def put(self, key, value):
        self.rc.set(key, value, ex=self.ttl)

    def get(self, key):
        return self.rc.get(key)

    def exists(self, key):
        return self.rc.exists(key)