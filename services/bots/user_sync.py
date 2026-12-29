import logging

import discord

from database.main.user.user_manager import ensure_users_exist


logger = logging.getLogger(__name__)


# ==================================================
# SYNC ONE GUILD
# ==================================================
async def sync_guild_members(
    guild: discord.Guild,
) -> bool:
    try:
        user_ids = [
            member.id
            for member in guild.members
            if not member.bot
        ]

        if user_ids:
            await ensure_users_exist(user_ids)

        return True

    except Exception:
        logger.exception(
            "[Sync] Gagal menyinkronkan members guild: %s (%s).",
            guild.name,
            guild.id,
        )
        return False


# ==================================================
# SYNC ALL GUILDS
# ==================================================

async def sync_all_members(bot: discord.Client):
    successful = 0
    failed_guilds = []

    for guild in bot.guilds:
        if await sync_guild_members(guild):
            successful += 1
        else:
            failed_guilds.append(f"{guild.name} ({guild.id})")

    if failed_guilds:
        logger.warning(
            "[Sync] Member synchronization incomplete. "
            "Successful: %s | Failed: %s | Total: %s. "
            "Failed Guilds: %s",
            successful,
            len(failed_guilds),
            len(bot.guilds),
            ", ".join(failed_guilds),
        )