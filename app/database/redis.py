import os

import redis
from dotenv import load_dotenv

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://127.0.0.1:6379/0")

redis_client = redis.from_url(
    REDIS_URL,
    decode_responses=True,  # returns Python str instead of bytes
)


def get_redis() -> redis.Redis:
    return redis_client
