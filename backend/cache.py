import time

_cache: dict = {}


def get_cached(key: str, ttl_seconds: int):
    if key in _cache:
        data, timestamp = _cache[key]
        if time.time() - timestamp < ttl_seconds:
            return data
    return None


def set_cached(key: str, data):
    _cache[key] = (data, time.time())
