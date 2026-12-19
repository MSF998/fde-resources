"""Start server.py as a subprocess, list its tools and call one."""
import asyncio
import sys
from pathlib import Path

from mcp import Client, StdioServerParameters


async def main():
    server = StdioServerParameters(
        command=sys.executable,
        args=[str(Path(__file__).with_name("server.py"))],
    )
    async with Client(server) as client:
        tools = await client.list_tools()
        for tool in tools.tools:
            print(f"- {tool.name}: {tool.description}")

        result = await client.call_tool("say_hello", {"user_name": "Sahnoon"})
        for content in result.content:
            if content.type == "text":
                print("Result:", content.text)


if __name__ == "__main__":
    asyncio.run(main())
