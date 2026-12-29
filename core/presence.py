import logging

import discord

logger = logging.getLogger(__name__)


async def set_bot_presence(bot: discord.Client):
    try:
        await bot.change_presence(
            activity=discord.CustomActivity(
                name="Version 1.3.1 | Free to use ✨",
            )
        )

    except Exception:
        logger.exception("Gagal memperbarui presence bot.")