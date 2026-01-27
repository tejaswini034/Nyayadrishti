# backend/app/services/cache_manager.py

import redis
import pickle
from typing import Any, Optional
from app.core.config import settings


class CacheManager:
    """
    Read-through cache with Redis fallback to memory.
    Used ONLY for read-heavy, non-sensitive data.
    """

    def __init__(self):
        self.redis = None
        self.memory_cache = {}

        if settings.REDIS_URL:
            try:
                self.redis = redis.from_url(settings.REDIS_URL)
                self.redis.ping()
            except Exception:
                self.redis = None

    def get(self, key: str) -> Optional[Any]:
        namespaced_key = f"nyayadrishti:{key}"

        try:
            if self.redis:
                value = self.redis.get(namespaced_key)
                return pickle.loads(value) if value else None
            return self.memory_cache.get(namespaced_key)
        except Exception:
            return None

    def set(self, key: str, value: Any, ttl: Optional[int] = None):
        namespaced_key = f"nyayadrishti:{key}"
        ttl = ttl or settings.CACHE_TTL

        try:
            if self.redis:
                self.redis.setex(
                    namespaced_key,
                    ttl,
                    pickle.dumps(value),
                )
            else:
                self.memory_cache[namespaced_key] = value
        except Exception:
            pass

    def delete(self, key: str):
        namespaced_key = f"nyayadrishti:{key}"

        try:
            if self.redis:
                self.redis.delete(namespaced_key)
            else:
                self.memory_cache.pop(namespaced_key, None)
        except Exception:
            pass

    def clear_prefix(self, prefix: str):
        full_prefix = f"nyayadrishti:{prefix}"

        try:
            if self.redis:
                keys = self.redis.keys(f"{full_prefix}*")
                if keys:
                    self.redis.delete(*keys)
            else:
                for k in list(self.memory_cache.keys()):
                    if k.startswith(full_prefix):
                        del self.memory_cache[k]
        except Exception:
            pass


cache_manager = CacheManager()
