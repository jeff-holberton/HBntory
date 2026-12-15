"""Retries the agent call"""


import asyncio
import re
from litellm.exceptions import RateLimitError


async def run_with_retry(call, retries=3, delay=10):
    """Runs an async function and retries it on rate limit errors."""
    for attempt in range(retries):
        try:
            return await call()
        except RateLimitError as e:
            print(f"rate limited, attempt {attempt + 1} of {retries}", flush=True)
            if attempt == retries - 1:
                raise
            match = re.search(r"try again in ([\d.]+)s", str(e))
            wait = float(match.group(1)) + 1 if match else delay * 2 ** attempt
            await asyncio.sleep(wait)