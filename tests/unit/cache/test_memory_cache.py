# Copyright (c) 2024 Microsoft Corporation.
# Licensed under the MIT License

"""Tests for MemoryCache child namespaces."""

import pytest
from graphrag_cache.memory_cache import MemoryCache


@pytest.fixture
def cache() -> MemoryCache:
    """Create a root MemoryCache."""
    return MemoryCache()


async def test_child_is_isolated_from_parent(cache: MemoryCache):
    child = cache.child("child")
    await cache.set("key", "root")
    await child.set("key", "child")

    assert await cache.get("key") == "root"
    assert await child.get("key") == "child"
    assert await child.has("key")
    assert await child.has("missing") is False


async def test_same_named_children_share_entries(cache: MemoryCache):
    first = cache.child("shared")
    second = cache.child("shared")
    await first.set("key", {"value": 1})

    assert await second.get("key") == {"value": 1}
    assert await second.has("key")


async def test_nested_children_use_their_own_namespace(cache: MemoryCache):
    parent = cache.child("a")
    nested = parent.child("b")

    await nested.set("key", "nested")
    await parent.set("key", "parent")

    assert await nested.get("key") == "nested"
    assert await parent.get("key") == "parent"
    assert await cache.get("key") is None


async def test_child_keys_are_not_flattened_into_paths(cache: MemoryCache):
    slash_key = cache.child("a")
    nested = cache.child("a/b")

    await slash_key.set("b/key", "slash")
    await nested.set("key", "nested")

    assert await slash_key.get("b/key") == "slash"
    assert await nested.get("key") == "nested"


async def test_child_get_many_and_delete(cache: MemoryCache):
    child = cache.child("child")
    await child.set("first", 1)
    await child.set("second", 2)

    assert await child.get_many(["first", "missing", "second"]) == {
        "first": 1,
        "second": 2,
    }

    await child.delete("first")
    assert await child.has("first") is False


async def test_child_clear_only_clears_its_namespace(cache: MemoryCache):
    child = cache.child("child")
    await cache.set("key", "root")
    await child.set("key", "child")

    await child.clear()

    assert await child.get("key") is None
    assert await cache.get("key") == "root"
