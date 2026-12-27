# Copyright (c) 2024 Microsoft Corporation.
# Licensed under the MIT License

"""MemoryCache implementation."""

from collections.abc import Sequence
from typing import Any

from graphrag_cache.cache import Cache


class _MemoryCacheStore:
    """Shared entry storage for a MemoryCache and its child caches."""

    def __init__(self) -> None:
        self.entries: dict[tuple[str, str], Any] = {}


class MemoryCache(Cache):
    """In memory cache class definition."""

    _store: _MemoryCacheStore
    _namespace: str

    def __init__(
        self,
        *,
        namespace: str = "",
        _store: _MemoryCacheStore | None = None,
        **kwargs: Any,
    ) -> None:
        """Init method definition."""
        self._store = _store if _store is not None else _MemoryCacheStore()
        self._namespace = namespace

    async def get(self, key: str) -> Any:
        """Get the value for the given key.

        Args:
            - key - The key to get the value for.
            - as_bytes - Whether or not to return the value as bytes.

        Returns
        -------
            - output - The value for the given key.
        """
        return self._store.entries.get((self._namespace, key))

    async def get_many(self, keys: Sequence[str]) -> dict[str, Any]:
        """Return existing cache values keyed by cache key."""
        return {
            key: value
            for key in dict.fromkeys(keys)
            if (value := self._store.entries.get((self._namespace, key))) is not None
        }

    async def set(self, key: str, value: Any, debug_data: dict | None = None) -> None:
        """Set the value for the given key.

        Args:
            - key - The key to set the value for.
            - value - The value to set.
        """
        self._store.entries[self._namespace, key] = value

    async def has(self, key: str) -> bool:
        """Return True if the given key exists in the storage.

        Args:
            - key - The key to check for.

        Returns
        -------
            - output - True if the key exists in the storage, False otherwise.
        """
        return (self._namespace, key) in self._store.entries

    async def delete(self, key: str) -> None:
        """Delete the given key from the storage.

        Args:
            - key - The key to delete.
        """
        del self._store.entries[self._namespace, key]

    async def clear(self) -> None:
        """Clear the storage."""
        for entry in [
            entry for entry in self._store.entries if entry[0] == self._namespace
        ]:
            del self._store.entries[entry]

    def child(self, name: str) -> "Cache":
        """Create a sub cache with the given name."""
        namespace = f"{self._namespace}/{name}" if self._namespace else name
        return MemoryCache(namespace=namespace, _store=self._store)
