
import sys
import asyncio

from ai_service.run_agents import run_agents


def main(topic: str) -> None:
    print(asyncio.run(run_agents(topic)))



if __name__ == "__main__":
    topic = " ".join(sys.argv[1:]) or input("Enter a topic: ")
    main(topic)