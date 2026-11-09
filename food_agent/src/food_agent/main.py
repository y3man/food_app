from pathlib import Path

from dotenv import load_dotenv
from pydantic_ai import Agent
from pydantic_ai.mcp import MCPToolset
from pydantic_ai.models.ollama import OllamaModel
from pydantic_ai.providers.ollama import OllamaProvider

load_dotenv()

mcp_server = MCPToolset(Path("../food_mcp/src/food_mcp/main.py"))

model = OllamaModel(
    # "hf.co/Qwen/Qwen3-4B-GGUF:Q4_K_M",
    "qwen3.5",
    provider=OllamaProvider(base_url="http://localhost:11434/v1")
)

agent = Agent(model, toolsets=[mcp_server])

if __name__ == "__main__":
    agent.to_cli_sync()
