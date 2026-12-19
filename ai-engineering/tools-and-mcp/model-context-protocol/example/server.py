"""A minimal MCP server (Python SDK v2) with one tool."""
from mcp.server import MCPServer

mcp = MCPServer("test-mcp-server")


@mcp.tool()
def say_hello(user_name: str) -> str:
    """Say hello to the user."""
    return f"Hello {user_name}"


if __name__ == "__main__":
    mcp.run(transport="stdio")  # nothing may print to stdout: it carries the protocol
