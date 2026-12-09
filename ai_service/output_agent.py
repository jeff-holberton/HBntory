
import os

from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from google.adk.models.lite_llm import LiteLlm
from google.adk.agents import LlmAgent, Agent

MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000/mcp")



def create_output_agent(input: str) -> Agent:
    mcp_tools = McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=MCP_SERVER_URL,
    ),
        tool_filter=["get_product", "list_products"],
    )

    instruction=(
        ""
    )
    if input:
        instruction=(
                "You fetch product data from tools. "
                "Call list_products when the user wants all products. "
                "Call get_product when the user wants one product. "
                "Always call a tool, never answer from memory. "
                "Return only the tool result."
            )
        
    return Agent(
        model=LiteLlm(model="groq/openai/gpt-oss-120b"),
        name="output_agent",
        instruction=instruction,
        tools=[mcp_tools],
)