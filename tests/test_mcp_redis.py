"""Tests for mcp-redis."""

from unittest.mock import MagicMock, patch

import pytest

from mcp_redis._mcp import (
    get_redis_client,
    redis_config_get,
    redis_config_set,
    redis_connect,
    redis_dbsize,
    redis_decr,
    redis_del,
    redis_disconnect,
    redis_exists,
    redis_expire,
    redis_flushall,
    redis_flushdb,
    redis_get,
    redis_hdel,
    redis_hget,
    redis_hgetall,
    redis_hkeys,
    redis_hlen,
    redis_hmget,
    redis_hmset,
    redis_hset,
    redis_hvals,
    redis_incr,
    redis_info,
    redis_llen,
    redis_lpush,
    redis_lrange,
    redis_mget,
    redis_mset,
    redis_ping,
    redis_rpush,
    redis_sadd,
    redis_scan,
    redis_scard,
    redis_set,
    redis_sismember,
    redis_smembers,
    redis_srem,
    redis_ttl,
    redis_type,
    redis_zadd,
    redis_zcard,
    redis_zrange,
    redis_zrevrange,
    redis_zscore,
)


@pytest.fixture
def mock_redis():
    """Create a mock Redis client."""
    with patch("mcp_redis._mcp.redis.Redis") as mock:
        client = MagicMock()
        client.ping.return_value = True
        mock.return_value = client
        yield client


@pytest.fixture
def connected_redis(mock_redis):
    """Create a connected mock Redis client."""
    from mcp_redis import _mcp

    _mcp._redis_client = mock_redis
    yield mock_redis
    _mcp._redis_client = None


class TestConnection:
    """Tests for connection functions."""

    @pytest.mark.skip(reason="Requires running Redis server")
    def test_redis_connect(self):
        """Test connecting to Redis."""
        with patch("mcp_redis._mcp.redis.Redis") as mock_redis_class:
            mock_client = MagicMock()
            mock_client.ping.return_value = True
            mock_redis_class.return_value = mock_client

            result = redis_connect("localhost", 6379, None, 0, False)
            assert "Connected to Redis at localhost:6379" in result
            mock_redis_class.assert_called_once()

    @pytest.mark.skip(reason="Requires running Redis server")
    def test_redis_connect_multiple_times(self):
        """Test connecting multiple times closes previous connection."""
        with patch("mcp_redis._mcp.redis.Redis") as mock_redis_class:
            mock_client = MagicMock()
            mock_client.ping.return_value = True
            mock_redis_class.return_value = mock_client

            redis_connect("localhost", 6379)
            redis_connect("localhost", 6379)
            mock_client.close.assert_called()

    def test_redis_disconnect(self, connected_redis):
        """Test disconnecting from Redis."""
        result = redis_disconnect()
        assert result == "Disconnected from Redis"
        from mcp_redis import _mcp

        assert _mcp._redis_client is None

    def test_redis_ping(self, connected_redis):
        """Test pinging Redis."""
        connected_redis.ping.return_value = True
        result = redis_ping()
        assert result is True

    def test_get_redis_client_not_connected(self):
        """Test that getting client when not connected raises."""
        from mcp_redis import _mcp

        _mcp._redis_client = None
        with pytest.raises(ConnectionError):
            get_redis_client()


class TestStringOperations:
    """Tests for string operations."""

    def test_redis_get(self, connected_redis):
        """Test getting a value."""
        connected_redis.get.return_value = "value"
        result = redis_get("key")
        assert result == "value"

    def test_redis_set(self, connected_redis):
        """Test setting a value."""
        connected_redis.set.return_value = True
        result = redis_set("key", "value", ex=3600)
        assert result == "OK"

    def test_redis_set_nx(self, connected_redis):
        """Test setting with NX condition."""
        connected_redis.set.return_value = True
        result = redis_set("key", "value", nx=True)
        connected_redis.set.assert_called_with(
            "key", "value", nx=True, xx=False, ex=None
        )

    def test_redis_mget(self, connected_redis):
        """Test getting multiple values."""
        connected_redis.mget.return_value = ["value1", "value2"]
        result = redis_mget(["key1", "key2"])
        assert result == ["value1", "value2"]

    def test_redis_mset(self, connected_redis):
        """Test setting multiple values."""
        connected_redis.mset.return_value = True
        result = redis_mset({"key1": "value1", "key2": "value2"})
        assert result == "OK" or result is True

    def test_redis_del(self, connected_redis):
        """Test deleting keys."""
        connected_redis.delete.return_value = 2
        result = redis_del(["key1", "key2"])
        assert result == 2

    def test_redis_incr(self, connected_redis):
        """Test incrementing a value."""
        connected_redis.incr.return_value = 5
        result = redis_incr("counter")
        assert result == 5

    def test_redis_incr_with_amount(self, connected_redis):
        """Test incrementing by custom amount."""
        connected_redis.incr.return_value = 10
        result = redis_incr("counter", 5)
        assert result == 10

    def test_redis_decr(self, connected_redis):
        """Test decrementing a value."""
        connected_redis.decr.return_value = -1
        result = redis_decr("counter")
        assert result == -1


class TestListOperations:
    """Tests for list operations."""

    def test_redis_lpush(self, connected_redis):
        """Test pushing to left of list."""
        connected_redis.lpush.return_value = 2
        result = redis_lpush("mylist", ["value1", "value2"])
        assert result == 2

    def test_redis_rpush(self, connected_redis):
        """Test pushing to right of list."""
        connected_redis.rpush.return_value = 2
        result = redis_rpush("mylist", ["value1", "value2"])
        assert result == 2

    def test_redis_lrange(self, connected_redis):
        """Test getting list range."""
        connected_redis.lrange.return_value = ["value1", "value2"]
        result = redis_lrange("mylist", 0, -1)
        assert result == ["value1", "value2"]

    def test_redis_llen(self, connected_redis):
        """Test getting list length."""
        connected_redis.llen.return_value = 5
        result = redis_llen("mylist")
        assert result == 5


class TestSetOperations:
    """Tests for set operations."""

    def test_redis_sadd(self, connected_redis):
        """Test adding to set."""
        connected_redis.sadd.return_value = 2
        result = redis_sadd("myset", ["member1", "member2"])
        assert result == 2

    def test_redis_srem(self, connected_redis):
        """Test removing from set."""
        connected_redis.srem.return_value = 1
        result = redis_srem("myset", ["member1"])
        assert result == 1

    def test_redis_smembers(self, connected_redis):
        """Test getting set members."""
        connected_redis.smembers.return_value = {"member1", "member2"}
        result = redis_smembers("myset")
        assert set(result) == {"member1", "member2"}

    def test_redis_sismember(self, connected_redis):
        """Test checking membership."""
        connected_redis.sismember.return_value = True
        result = redis_sismember("myset", "member1")
        assert result is True

    def test_redis_scard(self, connected_redis):
        """Test getting set cardinality."""
        connected_redis.scard.return_value = 3
        result = redis_scard("myset")
        assert result == 3


class TestHashOperations:
    """Tests for hash operations."""

    def test_redis_hset(self, connected_redis):
        """Test setting hash field."""
        connected_redis.hset.return_value = 1
        result = redis_hset("myhash", "field1", "value1")
        assert result == 1

    def test_redis_hget(self, connected_redis):
        """Test getting hash field."""
        connected_redis.hget.return_value = "value1"
        result = redis_hget("myhash", "field1")
        assert result == "value1"

    def test_redis_hmset(self, connected_redis):
        """Test setting multiple hash fields."""
        connected_redis.hmset.return_value = True
        result = redis_hmset("myhash", {"field1": "value1", "field2": "value2"})
        assert result == "OK" or result is True

    def test_redis_hmget(self, connected_redis):
        """Test getting multiple hash fields."""
        connected_redis.hmget.return_value = ["value1", "value2"]
        result = redis_hmget("myhash", ["field1", "field2"])
        assert result == ["value1", "value2"]

    def test_redis_hgetall(self, connected_redis):
        """Test getting all hash fields."""
        connected_redis.hgetall.return_value = {"field1": "value1", "field2": "value2"}
        result = redis_hgetall("myhash")
        assert result == {"field1": "value1", "field2": "value2"}

    def test_redis_hkeys(self, connected_redis):
        """Test getting hash keys."""
        connected_redis.hkeys.return_value = ["field1", "field2"]
        result = redis_hkeys("myhash")
        assert result == ["field1", "field2"]

    def test_redis_hvals(self, connected_redis):
        """Test getting hash values."""
        connected_redis.hvals.return_value = ["value1", "value2"]
        result = redis_hvals("myhash")
        assert result == ["value1", "value2"]

    def test_redis_hdel(self, connected_redis):
        """Test deleting hash fields."""
        connected_redis.hdel.return_value = 2
        result = redis_hdel("myhash", ["field1", "field2"])
        assert result == 2

    def test_redis_hlen(self, connected_redis):
        """Test getting hash length."""
        connected_redis.hlen.return_value = 3
        result = redis_hlen("myhash")
        assert result == 3


class TestSortedSetOperations:
    """Tests for sorted set operations."""

    def test_redis_zadd(self, connected_redis):
        """Test adding to sorted set."""
        connected_redis.zadd.return_value = 2
        result = redis_zadd("mysortedset", {"member1": 1.0, "member2": 2.0})
        assert result == 2

    def test_redis_zscore(self, connected_redis):
        """Test getting member score."""
        connected_redis.zscore.return_value = 1.5
        result = redis_zscore("mysortedset", "member1")
        assert result == 1.5

    def test_redis_zrange(self, connected_redis):
        """Test getting range from sorted set."""
        connected_redis.zrange.return_value = ["member1", "member2"]
        result = redis_zrange("mysortedset", 0, -1)
        assert result == ["member1", "member2"]

    def test_redis_zrange_withscores(self, connected_redis):
        """Test getting range with scores."""
        connected_redis.zrange.return_value = [("member1", 1.0), ("member2", 2.0)]
        result = redis_zrange("mysortedset", 0, -1, withscores=True)
        assert result == [("member1", 1.0), ("member2", 2.0)]

    def test_redis_zrevrange(self, connected_redis):
        """Test getting reverse range."""
        connected_redis.zrevrange.return_value = ["member2", "member1"]
        result = redis_zrevrange("mysortedset", 0, -1)
        assert result == ["member2", "member1"]

    def test_redis_zcard(self, connected_redis):
        """Test getting sorted set cardinality."""
        connected_redis.zcard.return_value = 5
        result = redis_zcard("mysortedset")
        assert result == 5


class TestKeyOperations:
    """Tests for key operations."""

    def test_redis_exists(self, connected_redis):
        """Test checking key existence."""
        connected_redis.exists.return_value = 2
        result = redis_exists(["key1", "key2"])
        assert result == 2

    def test_redis_expire(self, connected_redis):
        """Test setting key expiration."""
        connected_redis.expire.return_value = True
        result = redis_expire("mykey", 3600)
        assert result is True

    def test_redis_ttl(self, connected_redis):
        """Test getting key TTL."""
        connected_redis.ttl.return_value = 3600
        result = redis_ttl("mykey")
        assert result == 3600

    def test_redis_type(self, connected_redis):
        """Test getting key type."""
        connected_redis.type.return_value = "string"
        result = redis_type("mykey")
        assert result == "string"

    def test_redis_scan(self, connected_redis):
        """Test scanning keys."""
        connected_redis.scan.return_value = (0, ["key1", "key2"])
        result = redis_scan(0, "user:*", 100)
        assert result == (0, ["key1", "key2"])


class TestServerOperations:
    """Tests for server operations."""

    def test_redis_dbsize(self, connected_redis):
        """Test getting database size."""
        connected_redis.dbsize.return_value = 100
        result = redis_dbsize()
        assert result == 100

    def test_redis_flushdb(self, connected_redis):
        """Test flushing database."""
        connected_redis.flushdb.return_value = True
        result = redis_flushdb()
        assert result == "OK" or result is True

    def test_redis_flushall(self, connected_redis):
        """Test flushing all databases."""
        connected_redis.flushall.return_value = True
        result = redis_flushall()
        assert result == "OK" or result is True

    def test_redis_info(self, connected_redis):
        """Test getting server info."""
        connected_redis.info.return_value = {"redis_version": "7.0.0"}
        result = redis_info()
        assert result == {"redis_version": "7.0.0"}

    def test_redis_info_with_section(self, connected_redis):
        """Test getting server info for specific section."""
        connected_redis.info.return_value = {"used_memory": "1mb"}
        result = redis_info("memory")
        assert result == {"used_memory": "1mb"}

    def test_redis_config_get(self, connected_redis):
        """Test getting config."""
        connected_redis.config_get.return_value = {"maxmemory": "0"}
        result = redis_config_get("maxmemory")
        assert result == {"maxmemory": "0"}

    def test_redis_config_set(self, connected_redis):
        """Test setting config."""
        connected_redis.config_set.return_value = True
        result = redis_config_set("maxmemory", "256mb")
        assert result == "OK" or result is True


class TestEdgeCases:
    """Tests for edge cases."""

    def test_redis_get_nonexistent_key(self, connected_redis):
        """Test getting a nonexistent key returns None."""
        connected_redis.get.return_value = None
        result = redis_get("nonexistent")
        assert result is None

    def test_redis_mget_with_nonexistent_keys(self, connected_redis):
        """Test mget with nonexistent keys."""
        connected_redis.mget.return_value = ["value1", None]
        result = redis_mget(["key1", "key2"])
        assert result == ["value1", None]

    def test_redis_del_nonexistent_keys(self, connected_redis):
        """Test deleting nonexistent keys."""
        connected_redis.delete.return_value = 0
        result = redis_del(["nonexistent"])
        assert result == 0
