# step 1 : installation of required packages and libraries and setting up the environment variables
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("OPENAI_API_KEY")
print("OPENAI_API_KEY loaded:", bool(api_key))

sandbox_path = Path("sandbox_docs").resolve()
print("Sandbox path exists:", sandbox_path.exists())
print("Sandbox absolute path:", sandbox_path)

# step2 : Connect to the MCP Server; 
# importing the required libraries and setting up the connection to the MCP server
# Import MultiServerMCPClient from langchain_mcp_adapters.client, configure a connection to the local filesystem MCP server pointing only to your sandbox directory, and test the connection by listing available tools.

# Step 2.1: Inspected my Installed Library Version First in terminal using the command: pip show langchain-mcp-adapters
# Step 2.2: Updated mcp_langchain.py to Connect & List Tools

import asyncio
import os
import shutil
from pathlib import Path

from dotenv import load_dotenv
from langchain_mcp_adapters.client import MultiServerMCPClient


async def main() -> None:
    load_dotenv()

    # 1. Resolve the sandbox folder to an absolute path (least privilege)
    sandbox_path = Path("sandbox_docs").resolve()
    if not sandbox_path.exists():
        raise FileNotFoundError(f"Sandbox folder not found: {sandbox_path}")

    # 2. Resolve the exact npx executable (handles Windows npx.cmd cleanly)
    npx_cmd = shutil.which("npx.cmd") or shutil.which("npx")
    if not npx_cmd:
        raise FileNotFoundError(
            "npx was not found on PATH. Restart VS Code or check your Node.js install."
        )

    # 3. Configure the MCP client to launch the local filesystem MCP server
    client = MultiServerMCPClient(
        {
            "filesystem": {
                "transport": "stdio",
                "command": npx_cmd,
                "args": [
                    "-y",
                    "@modelcontextprotocol/server-filesystem",
                    str(sandbox_path),
                ],
            }
        }
    )

    # 4. Connect over JSON-RPC and discover available tools
    print(f"Connecting to filesystem MCP server scoped to: {sandbox_path}")
    tools = await client.get_tools()

    print(f"\nFound {len(tools)} MCP tools:")
    for tool in tools:
        desc_lines = [line.strip() for line in (tool.description or "").splitlines() if line.strip()]
        short_desc = desc_lines[0] if desc_lines else "(no description)"
        print(f"  - {tool.name}: {short_desc}")

    # 5. Probe for MCP resources (some servers expose none)
    if hasattr(client, "session"):
        print("\nChecking MCP resources...")
        try:
            async with client.session("filesystem") as session:
                resources_result = await session.list_resources()
                resources = getattr(resources_result, "resources", [])
                print(f"Found {len(resources)} MCP resources.")
                for res in resources:
                    print(f"  - {res.uri} ({res.name})")
        except Exception as exc:
            print(
                f"Resources unavailable or unsupported on this server: "
                f"{type(exc).__name__}: {exc}"
            )

    # Keep secret check without exposing the key itself
    print("\nOPENAI_API_KEY loaded:", bool(os.getenv("OPENAI_API_KEY")))


if __name__ == "__main__":
    asyncio.run(main())