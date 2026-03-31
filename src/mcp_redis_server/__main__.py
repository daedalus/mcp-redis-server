"""CLI entry point for mcp-redis-server."""

from mcp_redis_server import mcp


def main() -> int:
    """Run the MCP server."""
    mcp.run()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
