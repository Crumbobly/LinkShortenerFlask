import hashlib

from src.main.config import Config


class ShortenerService:

    def __init__(self):
        config = Config()
        self.counter = 0
        self.salt = config.SALT

    def shorten(self, url):
        new_url = str(self.counter) + self.salt + url
        hashed_url = hashlib.md5(new_url.encode()).hexdigest()
        self.counter += 1
        return hashed_url
