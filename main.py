from dotenv import load_dotenv
load_dotenv()

from ai_service.input_agent import input_agent

import sys
import asyncio

from google.adk.runners import InMemoryRunner
from google.genai import types


async def main(topic: str) -> None:
    runner = InMemoryRunner(agent=input_agent, app_name="input_agent")
    session = await runner.session_service.create_session(
        app_name="input_agent", user_id="user"
    )
    message = types.Content(role="user", parts=[types.Part(text=topic)])

    async for event in runner.run_async(
        user_id="user", session_id=session.id, new_message=message
    ):
        if event.is_final_response() and event.content:
            text = event.content.parts[0].text or ""
            print(text)



if __name__ == "__main__":
    topic = " ".join(sys.argv[1:]) or input("Enter a topic: ")
    asyncio.run(main(topic))