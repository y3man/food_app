"""Lazy-initialised pydantic-ai agent backed by Ollama + MCP toolset."""
from pathlib import Path

_REPO_ROOT = Path(__file__).parent.parent.parent.parent
MCP_PATH = _REPO_ROOT / "food_mcp" / "src" / "food_mcp" / "main.py"

_agent = None


def build_agent():
    """Return the singleton Agent, creating it on first call."""
    global _agent
    if _agent is not None:
        return _agent

    from pydantic_ai import Agent
    from pydantic_ai.mcp import MCPToolset
    from pydantic_ai.models.ollama import OllamaModel
    from pydantic_ai.providers.ollama import OllamaProvider

    toolset = MCPToolset(MCP_PATH)
    model = OllamaModel(
        "qwen3.5",
        provider=OllamaProvider(base_url="http://localhost:11434/v1"),
    )
    _agent = Agent(model, toolsets=[toolset])
    return _agent
