import os

from pydantic_ai import Agent
from pydantic_ai.mcp import MCPServerStdio

os.environ["GEMINI_API_KEY"] = "HAHA NOT HERE"

agent = Agent("google-gla:gemini-2.5-flash")

mcp_server = MCPServerStdio(command="python", args=["-m", "mcp.py"])
agent = Agent("google-gla:gemini-2.5-flash", mcp_servers=[mcp_server])
