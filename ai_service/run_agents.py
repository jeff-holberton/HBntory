from dotenv import load_dotenv
load_dotenv()

from ai_service.agents.input_agent import input_agent
from ai_service.agents.output_agent import create_output_agent
from ai_service.agents.requests_agent import create_requests_agent

import json

import sys
import asyncio

from google.adk.runners import InMemoryRunner
from google.genai import types

async def run_agents(topic: str) -> None:
    #Input Agent
    print("------Input Agent------")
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
            print(input_text)

    #Requests Agent
    print("------Requests Agent------")
    requests_agent = create_requests_agent(input_text)
    requests_runner = InMemoryRunner(agent=requests_agent, app_name="requests_agent")
    session = await requests_runner.session_service.create_session(
        app_name="requests_agent", user_id="user"
    )

    requests_message = types.Content(role="user", parts=[types.Part(text=input_text)])
    total = 0
    request_result = ""
    async for event in requests_runner.run_async(
        user_id="user", session_id=session.id, new_message=requests_message
    ):
        usage = event.usage_metadata
        if usage:
            total += usage.total_token_count or 0
            print(
                f"prompt: {usage.prompt_token_count}, "
                f"output: {usage.candidates_token_count}, "
                f"total: {usage.total_token_count}"
            )

        for resp in event.get_function_responses():
            request_result = json.dumps(resp.response)

    print("Agent total:", total)

    #Output Agent
    print("------Output Agent------")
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
            output_result = get_text(event)
            # print(output_result)

    return output_result


def get_text(event) -> str:
    return "".join(
        p.text for p in event.content.parts
        if p.text and not getattr(p, "thought", False)
    )