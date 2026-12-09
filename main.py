from dotenv import load_dotenv
load_dotenv()

from ai_service.input_agent import input_agent
from ai_service.output_agent import create_output_agent
from ai_service.requests_agent import create_requests_agent

import sys
import asyncio

from google.adk.runners import InMemoryRunner
from google.genai import types

async def main(topic: str) -> None:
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

    result = ""
    async for event in requests_runner.run_async(
        user_id="user", session_id=session.id, new_message=requests_message
    ):
        if event.is_final_response() and event.content:
            result = (event.content.parts[0].text or "")
            print(result)


if __name__ == "__main__":
    topic = " ".join(sys.argv[1:]) or input("Enter a topic: ")
    asyncio.run(main(topic))