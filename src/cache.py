"""
Cache Module
实现 LLM 调用结果缓存和性能优化
"""

import hashlib
import json
import os
import time
from datetime import datetime
from pathlib import Path
from typing import Any, Callable, Dict, Optional
from functools import wraps

from config import get_project_root


class CacheManager:
    """缓存管理器类"""

    def __init__(self, cache_dir: Optional[str] = None):
        self.cache_dir = Path(cache_dir or get_project_root() / "data/cache")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.default_ttl = 3600  # 默认 1 小时过期

    def _generate_key(self, prefix: str, *args, **kwargs) -> str:
        """生成缓存键"""
        key_data = {"args": args, "kwargs": kwargs}
        key_json = json.dumps(key_data, sort_keys=True, default=str)
        key_hash = hashlib.md5(key_json.encode()).hexdigest()
        return f"{prefix}_{key_hash}"

    def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        cache_file = self.cache_dir / f"{key}.json"

        if not cache_file.exists():
            return None

        try:
            with open(cache_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            # 检查是否过期
            if data.get("expires_at") and datetime.now().timestamp() > data["expires_at"]:
                cache_file.unlink()
                return None

            return data.get("value")
        except Exception:
            return None

    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """设置缓存值"""
        try:
            cache_file = self.cache_dir / f"{key}.json"

            cache_data = {
                "value": value,
                "created_at": datetime.now().isoformat(),
                "expires_at": datetime.now().timestamp() + (ttl or self.default_ttl),
            }

            with open(cache_file, "w", encoding="utf-8") as f:
                json.dump(cache_data, f, ensure_ascii=False, indent=2)

            return True
        except Exception:
            return False

    def delete(self, key: str) -> bool:
        """删除缓存值"""
        try:
            cache_file = self.cache_dir / f"{key}.json"
            if cache_file.exists():
                cache_file.unlink()
            return True
        except Exception:
            return False

    def clear(self, prefix: Optional[str] = None) -> int:
        """清除缓存"""
        cleared = 0

        for cache_file in self.cache_dir.glob("*.json"):
            if prefix and not cache_file.name.startswith(prefix):
                continue

            try:
                cache_file.unlink()
                cleared += 1
            except Exception:
                pass

        return cleared

    def cleanup_expired(self) -> int:
        """清理过期缓存"""
        cleaned = 0
        now = datetime.now().timestamp()

        for cache_file in self.cache_dir.glob("*.json"):
            try:
                with open(cache_file, "r", encoding="utf-8") as f:
                    data = json.load(f)

                if data.get("expires_at") and now > data["expires_at"]:
                    cache_file.unlink()
                    cleaned += 1
            except Exception:
                pass

        return cleaned


# 全局缓存管理器实例
cache_manager: CacheManager = CacheManager()


def cached(ttl: Optional[int] = None, prefix: str = ""):
    """
    缓存装饰器

    Args:
        ttl: 过期时间（秒）
        prefix: 缓存键前缀
    """

    def decorator(func: Callable) -> Callable:
        @wraps(func)
        async def async_wrapper(*args, **kwargs):
            key = cache_manager._generate_key(prefix, *args, **kwargs)
            cached_value = cache_manager.get(key)

            if cached_value is not None:
                return cached_value

            result = await func(*args, **kwargs)
            cache_manager.set(key, result, ttl)
            return result

        def sync_wrapper(*args, **kwargs):
            key = cache_manager._generate_key(prefix, *args, **kwargs)
            cached_value = cache_manager.get(key)

            if cached_value is not None:
                return cached_value

            result = func(*args, **kwargs)
            cache_manager.set(key, result, ttl)
            return result

        return async_wrapper

    return decorator


def cache_key_generator(func_name: str, *args, **kwargs) -> str:
    """生成缓存键（API版）"""
    return cache_manager._generate_key(func_name, *args, **kwargs)


def get_cache_value(key: str) -> Optional[Any]:
    """获取缓存值（API版）"""
    return cache_manager.get(key)


def set_cache_value(key: str, value: Any, ttl: Optional[int] = None) -> bool:
    """设置缓存值（API版）"""
    return cache_manager.set(key, value, ttl)


def clear_cache(prefix: Optional[str] = None) -> int:
    """清除缓存（API版）"""
    return cache_manager.clear(prefix)
