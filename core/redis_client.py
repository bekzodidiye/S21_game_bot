"""Redis client for caching and session management."""
import json
from typing import Optional, Any
from redis.asyncio import Redis
from core.config import settings


class RedisClient:
    """Redis client wrapper for async operations."""
    
    def __init__(self):
        self.redis: Optional[Redis] = None
    
    async def connect(self):
        """Connect to Redis server."""
        self.redis = Redis.from_url(
            settings.redis_url_str,
            encoding="utf-8",
            decode_responses=True
        )
        # Test connection
        await self.redis.ping()
    
    async def close(self):
        """Close Redis connection."""
        if self.redis:
            await self.redis.close()
    
    async def get(self, key: str) -> Optional[str]:
        """Get value by key."""
        if not self.redis:
            return None
        return await self.redis.get(key)
    
    async def set(
        self,
        key: str,
        value: Any,
        ex: Optional[int] = None
    ) -> bool:
        """
        Set key-value pair with optional expiration.
        
        Args:
            key: Cache key
            value: Value to store
            ex: Expiration time in seconds
        """
        if not self.redis:
            return False
        
        if isinstance(value, (dict, list)):
            value = json.dumps(value)
        
        return await self.redis.set(key, value, ex=ex)
    
    async def delete(self, key: str) -> bool:
        """Delete key."""
        if not self.redis:
            return False
        return bool(await self.redis.delete(key))
    
    async def exists(self, key: str) -> bool:
        """Check if key exists."""
        if not self.redis:
            return False
        return bool(await self.redis.exists(key))
    
    async def increment(self, key: str, amount: int = 1) -> int:
        """Increment counter."""
        if not self.redis:
            return 0
        return await self.redis.incrby(key, amount)
    
    async def expire(self, key: str, seconds: int) -> bool:
        """Set expiration for key."""
        if not self.redis:
            return False
        return await self.redis.expire(key, seconds)
    
    async def get_json(self, key: str) -> Optional[Any]:
        """Get JSON value by key."""
        value = await self.get(key)
        if value:
            try:
                return json.loads(value)
            except json.JSONDecodeError:
                return None
        return None
    
    async def set_json(
        self,
        key: str,
        value: Any,
        ex: Optional[int] = None
    ) -> bool:
        """Set JSON value."""
        return await self.set(key, json.dumps(value), ex=ex)
    
    # Subscription cache methods
    async def cache_subscription_check(
        self,
        user_id: int,
        is_subscribed: bool,
        ttl: int = 300
    ) -> bool:
        """Cache subscription check result."""
        key = f"subscription:{user_id}"
        return await self.set(key, str(is_subscribed), ex=ttl)
    
    async def get_cached_subscription(self, user_id: int) -> Optional[bool]:
        """Get cached subscription status."""
        key = f"subscription:{user_id}"
        value = await self.get(key)
        if value is not None:
            return value.lower() == "true"
        return None
    
    # Rate limiting methods
    async def check_rate_limit(
        self,
        user_id: int,
        limit: int,
        period: int
    ) -> bool:
        """
        Check if user exceeded rate limit.
        
        Returns:
            True if user is within limits, False if exceeded
        """
        key = f"rate_limit:{user_id}"
        count = await self.increment(key)
        
        if count == 1:
            await self.expire(key, period)
        
        return count <= limit


# Global Redis client instance
redis_client = RedisClient()
