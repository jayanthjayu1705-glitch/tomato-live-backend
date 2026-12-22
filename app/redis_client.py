import redis.asyncio as redis
from app.config import settings

redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True,max_connections=200,socket_timeout=35,socket_connect_timeout=35)