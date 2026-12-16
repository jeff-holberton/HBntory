"""Builds an agent that will determine what the user wants via input """


import os


from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StreamableHTTPConnectionParams
from google.adk.models.lite_llm import LiteLlm
from google.adk.agents import LlmAgent


input_agent = LlmAgent(
    model=LiteLlm(
        model="groq/openai/gpt-oss-120b",
        extra_body={"reasoning_effort": "low"}
        ),
    name="input_agent",
    instruction=(
        "You are an user request/input interpreter "
        "You take a users input and create a request for a request agent "
        "The request agent will use your output to call specfic tools to fit the request "
        "The available tools are: "
        "get_product: which will get a single product by product_id or product_name from the database "
        "list_products: which will get every product from both branches "
        "branch_products: which will return all products avaliable at a branch (melbourne or sydney) "
        "If the input is a product name, category, or id, use get_product. "
        "Use branch_products if they ask for all products from branch 1 or 2 "
        "If the user asks for products from Melbourne use branch 2, from Sydney used branch 1. "
        "Use list_products only when the user asks for all products and doesn't mention a branch . "
        "You must always call a tool. If the request is 'unavailable' or matches no other tool, call unavailable_request. "
    ),
    
)
