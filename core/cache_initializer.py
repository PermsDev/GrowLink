import logging

from database.growlink.emoji_manager import reload_emojis

logger = logging.getLogger(__name__)


async def initialize_caches():
    await reload_emojis()

    # logger.info("All caches initialized.")