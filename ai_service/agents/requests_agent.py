"""Builds an agent that will call an MCP tool"""


import os
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from google.adk.models.lite_llm import LiteLlm
from google.adk.agents import LlmAgent, Agent


MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000/mcp")


def strip_thoughts(callback_context, llm_request) -> None:
    """Removes the reasonings of agent"""
    for content in llm_request.contents:
        content.parts = [p for p in content.parts if not getattr(p, "thought", False)]
    llm_request.contents = [c for c in llm_request.contents if c.parts]
    return None


def skip_followup(tool, args, tool_context, tool_response):
    """Stops the model from summarizing the tool result."""
    tool_context.actions.skip_summarization = True
    return None


def create_requests_agent(input: str) -> Agent:
    """Creates an agent that will determine the users request from input"""

    mcp_tools = McpToolset(
        connection_params=StreamableHTTPConnectionParams(
            url=MCP_SERVER_URL,
    ),
    tool_filter=[
        "get_product",
        "list_products",
        "branch_products",
        "unavailable_request",
        ],
    )
    instruction=(
        ""
    )
    if input:
        instruction=(
                "You will take an input from another agent which tells you which tool to call "
                "You will call that tool from the mcp server and output the data received "
                "Do not format your response "
                "Call the tool named in the user message exactly once. "
                "After the tool returns, reply with only the word done "
                
            )
    return Agent(
        model=LiteLlm(
                model="groq/openai/gpt-oss-120b",
                extra_body={"reasoning_effort": "low"}
                ),
        name="requests_agent",
        instruction=instruction,
        tools=[mcp_tools],
        before_model_callback=strip_thoughts,
        after_tool_callback=skip_followup,
)
