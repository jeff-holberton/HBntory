
import sys
import asyncio

from ai_service.run_agents import run_agents

from litellm.exceptions import RateLimitError


import logging
import litellm

litellm.suppress_debug_info = True
logging.getLogger("LiteLLM").setLevel(logging.CRITICAL)
logging.getLogger("google_adk").setLevel(logging.CRITICAL)


def main(topic: str) -> None:
    try:
        print(asyncio.run(run_agents(topic)))
    except RateLimitError:
        print("Groq rate limit reached. Wait a minute and try again.")


if __name__ == "__main__":
    topic = " ".join(sys.argv[1:]) or input("Enter a topic: ")
    main(topic)