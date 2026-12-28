import discord
import logging

logger = logging.getLogger(__name__)

async def sync_commands(bot: discord.Client):
    synced = await bot.tree.sync()
    logger.info( f"[Sync] Global -> ({len(synced)} Commands)")
