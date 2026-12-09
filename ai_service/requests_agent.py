import os

from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from google.adk.models.lite_llm import LiteLlm
from google.adk.agents import LlmAgent, Agent

MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000/mcp")



def create_requests_agent(input: str) -> Agent:
    mcp_tools = McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=MCP_SERVER_URL,
    ),
    tool_filter=[
        "get_product",
        "list_products",
        ],
    )

    instruction=(
        ""
    )
    if input:
        instruction=(
                "You are a requests agent that  "
                "You will take an input from another agent which tells you which tool to call "
                "You will call that tool from the mcp server and output the data received "
                "The input to consider is: "
                f"{input} "
            )
        
    return Agent(
        model=LiteLlm(
                model="groq/openai/gpt-oss-120b",
                extra_body={"reasoning_effort": "low"}
                ),
        name="requests_agent",
        instruction=instruction,
        tools=[mcp_tools],
)