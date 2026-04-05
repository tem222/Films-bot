import asyncio
import logging
import sys

from bot import main as bot_main


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, stream=sys.stdout)
    asyncio.run(bot_main())
