"""Builds an agent that will create an output for a client """


import os


from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from google.adk.models.lite_llm import LiteLlm
from google.adk.agents import LlmAgent, Agent
from ai_service.tools.format_product_table import format_products_table


MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000/mcp")


def strip_thoughts(callback_context, llm_request):
    for content in llm_request.contents:
        content.parts = [p for p in content.parts if not getattr(p, "thought", False)]
    llm_request.contents = [c for c in llm_request.contents if c.parts]
    return None


def create_output_agent(input: str) -> Agent:
    instruction=(
        ""
    )
    if input:
        instruction=(
                "You are a formatter. Call format_products_table with the JSON in the user message. "
                "Return only the table."
                
            )
        
    return Agent(
         model=LiteLlm(
                model="groq/openai/gpt-oss-120b",
                extra_body={"reasoning_effort": "low"},
                ),
        name="output_agent",
        instruction=instruction,
        before_model_callback=strip_thoughts,
        tools=[format_products_table],
)
