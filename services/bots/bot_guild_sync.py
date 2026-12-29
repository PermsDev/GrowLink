import logging

from database.main.bots.bot_manager import add_bot
from database.main.bots.bot_guild_manager import (
    get_guilds_by_bot,
    add_bot_to_guild,
    remove_bot_from_guild,
)
from database.main.guilds.guild_manager import add_guild


logger = logging.getLogger(__name__)


# ==================================================
# SYNC BOT GUILDS
# ==================================================
async def sync_bot_guilds(bot):
    """
    Sinkronisasi guild yang terdaftar pada Discord dengan database.

    Aturan:
        - Guild baru:
            -> tambahkan ke guild_db
            -> tambahkan ke bot_guild_db

        - Guild yang sudah tidak dimasuki bot:
            -> hapus dari bot_guild_db

        - guild_db TIDAK PERNAH dihapus.
    """

    bot_id = bot.user.id

    try:
        # REGISTER BOT
        await add_bot(
            bot_id=bot_id,
            bot_name=bot.user.name,
        )

        # GUILD AKTUAL YANG DIMASUKI BOT
        current_guilds = {
            guild.id: guild
            for guild in bot.guilds
        }

        # GUILD YANG TERCATAT DI DATABASE
        registered_guilds = await get_guilds_by_bot(bot_id)

        registered_guild_ids = {
            guild["guild_id"]
            for guild in registered_guilds
        }

        # TAMBAHKAN GUILD BARU
        for guild_id, guild in current_guilds.items():

            await add_guild(
                guild_id=guild.id,
                guild_name=guild.name,
            )

            if guild_id not in registered_guild_ids:
                await add_bot_to_guild(
                    bot_id=bot_id,
                    guild_id=guild_id,
                )

        # HAPUS RELASI GUILD YANG SUDAH TIDAK DIMASUKI
        for guild_id in registered_guild_ids:

            if guild_id not in current_guilds:
                await remove_bot_from_guild(
                    bot_id=bot_id,
                    guild_id=guild_id,
                )

        # logger.info(
        #     "[Sync] Bot guilds berhasil disinkronkan (%s Guilds).",
        #     len(current_guilds),
        # )

    except Exception:
        logger.exception(
            "[Sync] Gagal menyinkronkan bot guilds (Bot ID: %s).",
            bot_id,
        )