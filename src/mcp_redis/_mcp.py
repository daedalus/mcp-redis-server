"""MCP Redis server implementation."""

from typing import Any

import fastmcp
import redis as redis_lib
from redis import Redis

# Re-export redis for test mocking
redis = redis_lib

mcp = fastmcp.FastMCP("mcp-redis")

_redis_client: Redis | None = None


def get_redis_client() -> Redis:
    """Get the Redis client, raising if not connected."""
    if _redis_client is None:
        raise ConnectionError("Not connected to Redis. Call redis_connect first.")
    return _redis_client


@mcp.tool()
def redis_connect(
    host: str = "localhost",
    port: int = 6379,
    password: str | None = None,
    db: int = 0,
    ssl: bool = False,
) -> str:
    """Connect to a Redis server.

    Args:
        host: Redis server hostname or IP address.
        port: Redis server port number.
        password: Redis server password (optional).
        db: Redis database number (0-15).
        ssl: Enable SSL/TLS connection.

    Returns:
        Connection status message.

    Example:
        >>> redis_connect("localhost", 6379, None, 0, False)
        "Connected to Redis at localhost:6379 (db 0)"
    """
    global _redis_client
    if _redis_client is not None:
        _redis_client.close()
    _redis_client = Redis(
        host=host,
        port=port,
        password=password,
        db=db,
        ssl=ssl,
        decode_responses=True,
    )
    _redis_client.ping()  # type: ignore[func-returns-value]
    return f"Connected to Redis at {host}:{port} (db {db})"


@mcp.tool()
def redis_disconnect() -> str:
    """Disconnect from the Redis server.

    Returns:
        Disconnection status message.

    Example:
        >>> redis_disconnect()
        "Disconnected from Redis"
    """
    global _redis_client
    if _redis_client is not None:
        _redis_client.close()
        _redis_client = None
    return "Disconnected from Redis"


@mcp.tool()
def redis_ping() -> str:
    """Ping the Redis server.

    Returns:
        PONG response if connected.

    Example:
        >>> redis_ping()
        "PONG"
    """
    client = get_redis_client()
    return client.ping()  # type: ignore[func-returns-value]


@mcp.tool()
def redis_get(key: str) -> str | None:
    """Get the value of a key.

    Args:
        key: The key to retrieve.

    Returns:
        The value at key, or None if key doesn't exist.

    Example:
        >>> redis_get("mykey")
        "myvalue"
    """
    client = get_redis_client()
    return client.get(key)  # type: ignore[func-returns-value]


@mcp.tool()
def redis_set(
    key: str,
    value: str,
    nx: bool = False,
    xx: bool = False,
    ex: int | None = None,
) -> str:
    """Set the value of a key.

    Args:
        key: The key to set.
        value: The value to set.
        nx: Only set if key doesn't exist.
        xx: Only set if key already exists.
        ex: Set expiration in seconds.

    Returns:
        OK if successful, None if condition not met.

    Example:
        >>> redis_set("mykey", "myvalue", ex=3600)
        "OK"
    """
    client = get_redis_client()
    result = client.set(key, value, nx=nx, xx=xx, ex=ex)
    return "OK" if result else str(result)


@mcp.tool()
def redis_mget(keys: list[str]) -> list[str | None]:
    """Get the values of multiple keys.

    Args:
        keys: List of keys to retrieve.

    Returns:
        List of values (None for missing keys).

    Example:
        >>> redis_mget(["key1", "key2"])
        ["value1", "value2"]
    """
    client = get_redis_client()
    return client.mget(keys)


@mcp.tool()
def redis_mset(items: dict[str, str]) -> str:
    """Set multiple key-value pairs.

    Args:
        items: Dictionary of key-value pairs to set.

    Returns:
        OK status.

    Example:
        >>> redis_mset({"key1": "value1", "key2": "value2"})
        "OK"
    """
    client = get_redis_client()
    return client.mset(items)


@mcp.tool()
def redis_del(keys: list[str]) -> int:
    """Delete one or more keys.

    Args:
        keys: List of keys to delete.

    Returns:
        Number of keys deleted.

    Example:
        >>> redis_del(["key1", "key2"])
        2
    """
    client = get_redis_client()
    return client.delete(*keys)


@mcp.tool()
def redis_incr(key: str, amount: int = 1) -> int:
    """Increment the value of a key.

    Args:
        key: The key to increment.
        amount: Amount to increment by (default: 1).

    Returns:
        New value after increment.

    Example:
        >>> redis_incr("counter")
        1
    """
    client = get_redis_client()
    return client.incr(key, amount)


@mcp.tool()
def redis_decr(key: str, amount: int = 1) -> int:
    """Decrement the value of a key.

    Args:
        key: The key to decrement.
        amount: Amount to decrement by (default: 1).

    Returns:
        New value after decrement.

    Example:
        >>> redis_decr("counter")
        -1
    """
    client = get_redis_client()
    return client.decr(key, amount)


@mcp.tool()
def redis_lpush(key: str, values: list[str]) -> int:
    """Push values to the left of a list.

    Args:
        key: The list key.
        values: Values to push.

    Returns:
        Length of the list after push.

    Example:
        >>> redis_lpush("mylist", ["value1", "value2"])
        2
    """
    client = get_redis_client()
    return client.lpush(key, *values)


@mcp.tool()
def redis_rpush(key: str, values: list[str]) -> int:
    """Push values to the right of a list.

    Args:
        key: The list key.
        values: Values to push.

    Returns:
        Length of the list after push.

    Example:
        >>> redis_rpush("mylist", ["value1", "value2"])
        2
    """
    client = get_redis_client()
    return client.rpush(key, *values)


@mcp.tool()
def redis_lrange(key: str, start: int = 0, stop: int = -1) -> list[str]:
    """Get a range of elements from a list.

    Args:
        key: The list key.
        start: Start index.
        stop: Stop index (-1 for all).

    Returns:
        List of elements in range.

    Example:
        >>> redis_lrange("mylist", 0, -1)
        ["value2", "value1"]
    """
    client = get_redis_client()
    return client.lrange(key, start, stop)


@mcp.tool()
def redis_llen(key: str) -> int:
    """Get the length of a list.

    Args:
        key: The list key.

    Returns:
        Length of the list.

    Example:
        >>> redis_llen("mylist")
        2
    """
    client = get_redis_client()
    return client.llen(key)


@mcp.tool()
def redis_sadd(key: str, members: list[str]) -> int:
    """Add members to a set.

    Args:
        key: The set key.
        members: Members to add.

    Returns:
        Number of members added.

    Example:
        >>> redis_sadd("myset", ["member1", "member2"])
        2
    """
    client = get_redis_client()
    return client.sadd(key, *members)


@mcp.tool()
def redis_srem(key: str, members: list[str]) -> int:
    """Remove members from a set.

    Args:
        key: The set key.
        members: Members to remove.

    Returns:
        Number of members removed.

    Example:
        >>> redis_srem("myset", ["member1"])
        1
    """
    client = get_redis_client()
    return client.srem(key, *members)


@mcp.tool()
def redis_smembers(key: str) -> list[str]:
    """Get all members of a set.

    Args:
        key: The set key.

    Returns:
        List of all members.

    Example:
        >>> redis_smembers("myset")
        ["member1", "member2"]
    """
    client = get_redis_client()
    return list(client.smembers(key))


@mcp.tool()
def redis_sismember(key: str, member: str) -> bool:
    """Check if a member exists in a set.

    Args:
        key: The set key.
        member: Member to check.

    Returns:
        True if member exists.

    Example:
        >>> redis_sismember("myset", "member1")
        True
    """
    client = get_redis_client()
    return client.sismember(key, member)


@mcp.tool()
def redis_scard(key: str) -> int:
    """Get the size of a set.

    Args:
        key: The set key.

    Returns:
        Number of members in the set.

    Example:
        >>> redis_scard("myset")
        2
    """
    client = get_redis_client()
    return client.scard(key)


@mcp.tool()
def redis_hset(key: str, field: str, value: str) -> int:
    """Set a field in a hash.

    Args:
        key: The hash key.
        field: Field name.
        value: Field value.

    Returns:
        1 if new field, 0 if updated.

    Example:
        >>> redis_hset("myhash", "field1", "value1")
        1
    """
    client = get_redis_client()
    return client.hset(key, field, value)


@mcp.tool()
def redis_hget(key: str, field: str) -> str | None:
    """Get a field from a hash.

    Args:
        key: The hash key.
        field: Field name.

    Returns:
        Field value or None.

    Example:
        >>> redis_hget("myhash", "field1")
        "value1"
    """
    client = get_redis_client()
    return client.hget(key, field)


@mcp.tool()
def redis_hmset(key: str, items: dict[str, str]) -> str:
    """Set multiple fields in a hash.

    Args:
        key: The hash key.
        items: Dictionary of field-value pairs.

    Returns:
        OK status.

    Example:
        >>> redis_hmset("myhash", {"field1": "value1", "field2": "value2"})
        "OK"
    """
    client = get_redis_client()
    return client.hmset(key, items)


@mcp.tool()
def redis_hmget(key: str, fields: list[str]) -> list[str | None]:
    """Get multiple fields from a hash.

    Args:
        key: The hash key.
        fields: List of field names.

    Returns:
        List of field values.

    Example:
        >>> redis_hmget("myhash", ["field1", "field2"])
        ["value1", "value2"]
    """
    client = get_redis_client()
    return client.hmget(key, fields)


@mcp.tool()
def redis_hgetall(key: str) -> dict[str, str]:
    """Get all fields and values from a hash.

    Args:
        key: The hash key.

    Returns:
        Dictionary of all field-value pairs.

    Example:
        >>> redis_hgetall("myhash")
        {"field1": "value1", "field2": "value2"}
    """
    client = get_redis_client()
    return client.hgetall(key)


@mcp.tool()
def redis_hkeys(key: str) -> list[str]:
    """Get all field names from a hash.

    Args:
        key: The hash key.

    Returns:
        List of field names.

    Example:
        >>> redis_hkeys("myhash")
        ["field1", "field2"]
    """
    client = get_redis_client()
    return client.hkeys(key)


@mcp.tool()
def redis_hvals(key: str) -> list[str]:
    """Get all field values from a hash.

    Args:
        key: The hash key.

    Returns:
        List of field values.

    Example:
        >>> redis_hvals("myhash")
        ["value1", "value2"]
    """
    client = get_redis_client()
    return client.hvals(key)


@mcp.tool()
def redis_hdel(key: str, fields: list[str]) -> int:
    """Delete fields from a hash.

    Args:
        key: The hash key.
        fields: List of fields to delete.

    Returns:
        Number of fields deleted.

    Example:
        >>> redis_hdel("myhash", ["field1"])
        1
    """
    client = get_redis_client()
    return client.hdel(key, *fields)


@mcp.tool()
def redis_hlen(key: str) -> int:
    """Get the number of fields in a hash.

    Args:
        key: The hash key.

    Returns:
        Number of fields.

    Example:
        >>> redis_hlen("myhash")
        2
    """
    client = get_redis_client()
    return client.hlen(key)


@mcp.tool()
def redis_zadd(key: str, members: dict[str, float]) -> int:
    """Add members with scores to a sorted set.

    Args:
        key: The sorted set key.
        members: Dictionary of member-score pairs.

    Returns:
        Number of members added.

    Example:
        >>> redis_zadd("mysortedset", {"member1": 1.0, "member2": 2.0})
        2
    """
    client = get_redis_client()
    return client.zadd(key, members)


@mcp.tool()
def redis_zscore(key: str, member: str) -> float | None:
    """Get the score of a member in a sorted set.

    Args:
        key: The sorted set key.
        member: Member name.

    Returns:
        Member's score or None.

    Example:
        >>> redis_zscore("mysortedset", "member1")
        1.0
    """
    client = get_redis_client()
    return client.zscore(key, member)


@mcp.tool()
def redis_zrange(
    key: str,
    start: int = 0,
    stop: int = -1,
    withscores: bool = False,
) -> list[Any]:
    """Get a range of members from a sorted set.

    Args:
        key: The sorted set key.
        start: Start index.
        stop: Stop index (-1 for all).
        withscores: Include scores in output.

    Returns:
        List of members (or member-score pairs).

    Example:
        >>> redis_zrange("mysortedset", 0, -1, True)
        ["member1", 1.0]
    """
    client = get_redis_client()
    return client.zrange(key, start, stop, withscores=withscores)


@mcp.tool()
def redis_zrevrange(
    key: str,
    start: int = 0,
    stop: int = -1,
    withscores: bool = False,
) -> list[Any]:
    """Get a range of members from a sorted set in reverse order.

    Args:
        key: The sorted set key.
        start: Start index.
        stop: Stop index (-1 for all).
        withscores: Include scores in output.

    Returns:
        List of members in reverse order.

    Example:
        >>> redis_zrevrange("mysortedset", 0, -1, True)
        ["member2", 2.0]
    """
    client = get_redis_client()
    return client.zrevrange(key, start, stop, withscores=withscores)


@mcp.tool()
def redis_zcard(key: str) -> int:
    """Get the size of a sorted set.

    Args:
        key: The sorted set key.

    Returns:
        Number of members.

    Example:
        >>> redis_zcard("mysortedset")
        2
    """
    client = get_redis_client()
    return client.zcard(key)


@mcp.tool()
def redis_exists(keys: list[str]) -> int:
    """Check if keys exist.

    Args:
        keys: List of keys to check.

    Returns:
        Number of keys that exist.

    Example:
        >>> redis_exists(["key1", "key2"])
        1
    """
    client = get_redis_client()
    return client.exists(*keys)


@mcp.tool()
def redis_expire(key: str, seconds: int) -> bool:
    """Set expiration time on a key.

    Args:
        key: The key to expire.
        seconds: Expiration time in seconds.

    Returns:
        True if timeout was set.

    Example:
        >>> redis_expire("mykey", 3600)
        True
    """
    client = get_redis_client()
    return client.expire(key, seconds)


@mcp.tool()
def redis_ttl(key: str) -> int:
    """Get the time to live for a key.

    Args:
        key: The key to check.

    Returns:
        Seconds until expiration (-1 if no expire, -2 if key doesn't exist).

    Example:
        >>> redis_ttl("mykey")
        3599
    """
    client = get_redis_client()
    return client.ttl(key)


@mcp.tool()
def redis_type(key: str) -> str:
    """Get the type of a key.

    Args:
        key: The key to check.

    Returns:
        Type string (string, list, set, zset, hash, none).

    Example:
        >>> redis_type("mykey")
        "string"
    """
    client = get_redis_client()
    return client.type(key)


@mcp.tool()
def redis_scan(
    cursor: int = 0, match: str | None = None, count: int = 100
) -> tuple[int, list[str]]:
    """Scan keys matching a pattern.

    Args:
        cursor: Cursor position (0 to start).
        match: Pattern to match (e.g., "user:*").
        count: Number of keys to return per call.

    Returns:
        Tuple of (next cursor, list of keys).

    Example:
        >>> redis_scan(0, "user:*", 100)
        (1234, ["user:1", "user:2"])
    """
    client = get_redis_client()
    return client.scan(cursor=cursor, match=match, count=count)


@mcp.tool()
def redis_dbsize() -> int:
    """Get the number of keys in the current database.

    Returns:
        Number of keys.

    Example:
        >>> redis_dbsize()
        42
    """
    client = get_redis_client()
    return client.dbsize()


@mcp.tool()
def redis_flushdb() -> str:
    """Flush all keys in the current database.

    Returns:
        OK status.

    Example:
        >>> redis_flushdb()
        "OK"
    """
    client = get_redis_client()
    return client.flushdb()


@mcp.tool()
def redis_flushall() -> str:
    """Flush all keys in all databases.

    Returns:
        OK status.

    Example:
        >>> redis_flushall()
        "OK"
    """
    client = get_redis_client()
    return client.flushall()


@mcp.tool()
def redis_info(section: str | None = None) -> dict[str, Any]:
    """Get Redis server information.

    Args:
        section: Info section (default: all).

    Returns:
        Dictionary of server information.

    Example:
        >>> redis_info()
        {"redis_version": "7.0.0", ...}
    """
    client = get_redis_client()
    info = client.info(section)
    if isinstance(info, str):
        return {"raw": info}
    return info


@mcp.tool()
def redis_config_get(pattern: str) -> dict[str, str]:
    """Get Redis configuration.

    Args:
        pattern: Configuration pattern to match.

    Returns:
        Dictionary of configuration values.

    Example:
        >>> redis_config_get("maxmemory")
        {"maxmemory": "0"}
    """
    client = get_redis_client()
    return client.config_get(pattern)


@mcp.tool()
def redis_config_set(name: str, value: str) -> str:
    """Set Redis configuration.

    Args:
        name: Configuration parameter name.
        value: Configuration value.

    Returns:
        OK status.

    Example:
        >>> redis_config_set("maxmemory", "256mb")
        "OK"
    """
    client = get_redis_client()
    return client.config_set(name, value)
