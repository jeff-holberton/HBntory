"""Runs agents in succession"""


from dotenv import load_dotenv
load_dotenv()


from ai_service.agents.input_agent import input_agent
from ai_service.agents.output_agent import create_output_agent
from ai_service.agents.requests_agent import create_requests_agent
from ai_service.tools.format_product_table import format_products_table


import json
from html import escape


from google.adk.runners import InMemoryRunner
from google.genai import types


async def run_agents(topic: str) -> str:
    """Runs agents in succession, passing along outputs, returning a string"""
    #Input Agent
    input_text = ""
    input_runner = InMemoryRunner(agent=input_agent, app_name="input_agent")
    session = await input_runner.session_service.create_session(
        app_name="input_agent", user_id="user"
    )
    message = types.Content(role="user", parts=[types.Part(text=topic)])

    async for event in input_runner.run_async(
        user_id="user", session_id=session.id, new_message=message
    ):
        if event.is_final_response() and event.content:
            input_text = event.content.parts[0].text or ""
    
    #Requests Agent
    requests_agent = create_requests_agent(input_text)
    requests_runner = InMemoryRunner(agent=requests_agent, app_name="requests_agent")
    session = await requests_runner.session_service.create_session(
        app_name="requests_agent", user_id="user"
    )

    requests_message = types.Content(role="user", parts=[types.Part(text=input_text)])
    
    request_result = ""
    tool_name = None
    tool_response = None

    async for event in requests_runner.run_async(
        user_id="user", session_id=session.id, new_message=requests_message
    ):
        for resp in event.get_function_responses():
            print("function resp: %s", resp.name, flush=True)
            tool_name = resp.name
            tool_response = resp.response

    print("tool called:", tool_name, flush=True)

    #Output Agent
    if tool_name == "get_product":
        request_result = json.dumps(tool_response)
        output_agent = create_output_agent(request_result)
        output_runner = InMemoryRunner(agent=output_agent, app_name="output_agent")
        session = await output_runner.session_service.create_session(
            app_name="output_agent", user_id="user"
        )

        output_message = types.Content(role="user", parts=[types.Part(text=request_result)])

        output_result = ""
        async for event in output_runner.run_async(
            user_id="user", session_id=session.id, new_message=output_message
        ):
            if event.is_final_response() and event.content:
                text = get_text(event)
                if text:
                    return escape(text)
                  
    elif tool_name == "list_products" or tool_name == "branch_products":
        data = tool_response["structuredContent"]["result"]
        if isinstance(data, str):
            data = json.loads(data)
        return format_products_table(data)
    return "Sorry, I couldn't find that product."

def get_text(event) -> str:
    """Grabs only text from an AI output"""
    return "".join(
        p.text for p in event.content.parts
        if p.text and not getattr(p, "thought", False)
    )
