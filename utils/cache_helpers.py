"""Cache helper utilities."""
import hashlib
import json
from functools import wraps

from django.core.cache import cache
from django.conf import settings


def generate_cache_key(prefix, *args, **kwargs):
    """Generate a deterministic cache key from arguments."""
    key_data = json.dumps({"args": args, "kwargs": kwargs}, sort_keys=True, default=str)
    hash_key = hashlib.md5(key_data.encode()).hexdigest()
    return f"{prefix}:{hash_key}"


def cached(timeout=None, prefix="default"):
    """Decorator to cache function results."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            cache_key = generate_cache_key(prefix, func.__name__, *args, **kwargs)
            result = cache.get(cache_key)

            if result is not None:
                return result

            result = func(*args, **kwargs)
            cache_timeout = timeout or getattr(settings, "WEATHER_CACHE_TIMEOUT", 600)
            cache.set(cache_key, result, cache_timeout)
            return result
        return wrapper
    return decorator


def invalidate_cache(prefix):
    """Invalidate all cache entries with given prefix."""
    # Note: In production with Redis, use scan_iter
    # For simplicity, this is a placeholder
    pass
