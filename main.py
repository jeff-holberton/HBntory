

import sys
import asyncio


from ai_service.run_agents import run_agents


from litellm.exceptions import RateLimitError


import logging
import litellm


from web.web_app import startApp


litellm.suppress_debug_info = True
logging.getLogger("LiteLLM").setLevel(logging.CRITICAL)
logging.getLogger("google_adk").setLevel(logging.CRITICAL)


def main() -> None:
    startApp()

if __name__ == "__main__":
    main()