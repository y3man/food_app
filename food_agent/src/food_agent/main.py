from dotenv import load_dotenv
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPToolset

load_dotenv()

mcp_server = MCPToolset("mcp.py")
agent = Agent("google:gemini-3.8-flash", toolsets=[mcp_server])

agent.to_cli_sync()
