# SPEC.md — mcp-redis

## Purpose

MCP server that exposes the Redis API to AI models through the Model Context Protocol. Enables AI assistants to interact with Redis databases for caching, session storage, and data management operations.

## Scope

### What IS in scope
- Connection management (connect, disconnect, ping)
- String operations (get, set, setex, mget, mset, del, incr, decr, append, strlen)
- List operations (lpush, rpush, lpop, rpop, lrange, llen, lset, lindex)
- Set operations (sadd, srem, smembers, sismember, scard, sunion, sinter, sdiff)
- Hash operations (hset, hget, hmset, hmget, hdel, hkeys, hvals, hgetall, hexists, hlen)
- Sorted set operations (zadd, zscore, zrange, zrevrange, zrank, zrevrank, zcard, zrem)
- Key operations (exists, expire, expireat, ttl, persist, keys, scan, type, rename, renamenx)
- Server operations (dbsize, flushdb, flushall, info, config get, config set)
- Pub/Sub operations (publish, subscribe - via resource)

### What is NOT in scope
- Cluster operations (cluster addslots, cluster meet, etc.)
- Lua scripting (eval, evalsha)
- Transactions (multi, exec, watch, unwatch)
- Redis ACL management
- Memory management commands

## Public API / Interface

### Tools (MCP tools)

#### Connection Tools
- `redis_connect(host: str, port: int, password: str | None, db: int, ssl: bool) -> str` - Connect to Redis server
- `redis_disconnect() -> str` - Disconnect from Redis server
- `redis_ping() -> str` - Ping the Redis server

#### String Tools
- `redis_get(key: str) -> str | None` - Get value by key
- `redis_set(key: str, value: str, nx: bool, xx: bool, ex: int | None) -> str` - Set key-value
- `redis_mget(keys: list[str]) -> list[str | None]` - Get multiple values
- `redis_mset(items: dict[str, str]) -> str` - Set multiple key-values
- `redis_del(keys: list[str]) -> int` - Delete keys
- `redis_incr(key: str, amount: int) -> int` - Increment value
- `redis_decr(key: str, amount: int) -> int` - Decrement value

#### List Tools
- `redis_lpush(key: str, values: list[str]) -> int` - Push to left
- `redis_rpush(key: str, values: list[str]) -> int` - Push to right
- `redis_lrange(key: str, start: int, stop: int) -> list[str]` - Get range
- `redis_llen(key: str) -> int` - Get list length

#### Set Tools
- `redis_sadd(key: str, members: list[str]) -> int` - Add members
- `redis_srem(key: str, members: list[str]) -> int` - Remove members
- `redis_smembers(key: str) -> list[str]` - Get all members
- `redis_sismember(key: str, member: str) -> bool` - Check membership
- `redis_scard(key: str) -> int` - Get set size

#### Hash Tools
- `redis_hset(key: str, field: str, value: str) -> int` - Set hash field
- `redis_hget(key: str, field: str) -> str | None` - Get hash field
- `redis_hmset(key: str, items: dict[str, str]) -> str` - Set multiple hash fields
- `redis_hmget(key: str, fields: list[str]) -> list[str | None]` - Get multiple hash fields
- `redis_hgetall(key: str) -> dict[str, str]` - Get all hash fields
- `redis_hkeys(key: str) -> list[str]` - Get all hash keys
- `redis_hvals(key: str) -> list[str]` - Get all hash values
- `redis_hdel(key: str, fields: list[str]) -> int` - Delete hash fields
- `redis_hlen(key: str) -> int` - Get hash length

#### Sorted Set Tools
- `redis_zadd(key: str, members: dict[str, float]) -> int` - Add scored members
- `redis_zscore(key: str, member: str) -> float | None` - Get member score
- `redis_zrange(key: str, start: int, stop: int, withscores: bool) -> list` - Get range
- `redis_zrevrange(key: str, start: int, stop: int, withscores: bool) -> list` - Get reverse range
- `redis_zcard(key: str) -> int` - Get set size

#### Key Tools
- `redis_exists(keys: list[str]) -> int` - Check key existence
- `redis_expire(key: str, seconds: int) -> bool` - Set expiration
- `redis_ttl(key: str) -> int` - Get time to live
- `redis_type(key: str) -> str` - Get key type
- `redis_redis_scan(cursor: int, match: str | None, count: int) -> tuple[int, list[str]]` - Scan keys

#### Server Tools
- `redis_dbsize() -> int` - Get database size
- `redis_flushdb() -> str` - Flush current database
- `redis_info(section: str | None) -> dict` - Get server info

### Resources (MCP resources)

- `redis://connection-info` - Current connection status
- `redis://pubsub` - Pub/Sub messages (when subscribed)

### Configuration

Environment variables:
- `REDIS_HOST` - Redis host (default: localhost)
- `REDIS_PORT` - Redis port (default: 6379)
- `REDIS_PASSWORD` - Redis password (optional)
- `REDIS_DB` - Redis database number (default: 0)
- `REDIS_SSL` - Enable SSL (default: false)

## Data Formats

All keys and values are strings. Hash fields are string-string mappings. Sorted set scores are floats.

## Edge Cases

1. Connection failure - raise ConnectionError with descriptive message
2. Invalid key type for operation - raise TypeError with expected type
3. Key does not exist - return None/null for single lookups, skip for multi
4. Expired keys - Redis handles automatically
5. SSL connection errors - raise ConnectionError with SSL-specific message

## Performance & Constraints

- All operations are synchronous; consider async for high-throughput scenarios
- Use SCAN instead of KEYS for production workloads
- Connection pooling recommended for production
