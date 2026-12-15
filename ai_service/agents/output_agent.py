"""Builds an agent that will create an output for a client """


import os


from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from google.adk.models.lite_llm import LiteLlm
from google.adk.agents import LlmAgent, Agent



MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000/mcp")


def strip_thoughts(callback_context, llm_request):
    """Strips first thoughts from agent output"""
    for content in llm_request.contents:
        content.parts = [p for p in content.parts if not getattr(p, "thought", False)]
    llm_request.contents = [c for c in llm_request.contents if c.parts]
    return None


def create_output_agent(input: str) -> Agent:
    """Creates an agent that will output infortmation about a product"""
    instruction=(
        ""
    )
    if input:
        instruction=(
                "You format a string input into information regarding a product "
                "Take the information given to you and output a client friendly response "
                "Do not format for markdown, use plain text "
                "Do not use * or -  "
            )
        
    return Agent(
         model=LiteLlm(
                model="groq/openai/gpt-oss-120b",
                extra_body={"reasoning_effort": "low"},
                ),
        name="output_agent",
        instruction=instruction,
        before_model_callback=strip_thoughts,
)
