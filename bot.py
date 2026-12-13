import asyncio
import logging

import discord
from discord.ext import commands
import os
import uvicorn

from services.api.server import create_api

from core.loader import load_cogs
from core.presence import set_bot_presence
from core.sync import sync_commands

from database.database import (
    init_databases,
    close_databases,
)

from database.growlink.emoji_manager import reload_emojis
from events.guild.guild_join import handle_guild_join
from events.guild.guild_remove import handle_guild_remove
from events.member.member_join import handle_member_join
from events.message.message_create import handle_message_create

from services.bots.bot_guild_sync import sync_bot_guilds
from services.bots.guild_key_sync import sync_guild_keys
from services.bots.user_sync import (
    sync_all_members,
    sync_guild_members,
)

from services.phishing.review_restore import restore_phishing_review_views

from utils.moderation.delete_scheduler import delete_checker
from views.phishing.phishing_database_review_view import (
    PhishingDatabaseReviewView,
)

from views.components.emoji.review.review_view import EmojiReviewView
from views.moderation.timeout_view import RemoveTimeoutButton
from views.commands.introduction.introduction_view import IntroductionView
from views.commands.promote.promote_view import PromoteView, PromoteViews
from views.commands.promote.promotion.dm_user.dm_user_button import PromoteDMUserButton

# ======================
# ENVIRONMENT
# ======================

from config.settings import DISCORD_TOKEN
if not DISCORD_TOKEN:
    raise RuntimeError("DISCORD_TOKEN tidak ditemukan. Periksa file .env.")


# ======================
# LOGGING
# ======================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

class DiscordReconnectFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        return not (
            record.name == "discord.gateway"
            and "has successfully RESUMED session" in record.getMessage()
        )


reconnect_filter = DiscordReconnectFilter()

logging.getLogger("discord.gateway").addFilter(
    reconnect_filter
)

for handler in logging.getLogger().handlers:
    handler.addFilter(reconnect_filter)

logging.getLogger("asyncmy").setLevel(logging.ERROR)
logging.getLogger("discord").setLevel(logging.INFO)

logger = logging.getLogger("growlink")

# ======================
# INTENTS
# ======================

intents = discord.Intents.default()
intents.members = True
intents.message_content = True


# ======================
# BOT CLASS
# ======================

class GrowLink(commands.Bot):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.delete_task = None
        self._databases_initialized = False
        self.api_server = None
        self.api_task = None

    async def setup_hook(self):
        logger.info("Memulai setup GrowLink...")

        try:
            await init_databases()
            self._databases_initialized = True
            logger.info("Database berhasil diinisialisasi.")
            await reload_emojis()
            await load_cogs(self)
            await sync_commands(self)

            self.add_view(IntroductionView())
            PromoteViews.register(self)
            
            self.add_dynamic_items(
                RemoveTimeoutButton,
                PromoteDMUserButton
            )

            # Restore review views
            await restore_phishing_review_views(self)
            self.add_view(PhishingDatabaseReviewView())       
            self.add_view(EmojiReviewView(self))
            
            await self.start_api()

        except Exception:
            logger.exception("Terjadi kesalahan saat setup GrowLink.")
            raise
        
    async def start_api(self):
        app = create_api(self)

        config = uvicorn.Config(
            app,
            host="0.0.0.0",
            port=int(os.getenv("INTERNAL_API_PORT", "8766")),
            log_level="warning",
            access_log=False,
        )

        self.api_server = uvicorn.Server(config)

        self.api_task = asyncio.create_task(
            self.api_server.serve(),
            name="growlink-api-server",
        )

        logger.info("GrowLink Internal API started on port 8766.")

    async def close(self):
        logger.info("Menutup GrowLink...")
        
        # Stop Internal API
        if self.api_server is not None:
            self.api_server.should_exit = True

        if self.delete_task is not None and not self.delete_task.done():
            self.delete_task.cancel()

            try:
                await self.delete_task
            except asyncio.CancelledError:
                pass
            except Exception:
                logger.exception("Kesalahan saat menghentikan delete checker.")

        if self._databases_initialized:
            try:
                await close_databases()
                logger.info("Koneksi database ditutup.")
            except Exception:
                logger.exception("Gagal menutup koneksi database.")

        await super().close()


# ======================
# CREATE BOT
# ======================

bot = GrowLink(
    command_prefix="!",
    intents=intents,
)

_ready_synced = False


# ======================
# READY EVENT
# ======================

@bot.event
async def on_ready():
    global _ready_synced

    logger.info("=" * 40)
    logger.info("GrowLink online sebagai: %s", bot.user)
    logger.info("Bot ID: %s", bot.user.id)
    logger.info("discord.py version: %s", discord.__version__)
    logger.info("=" * 40)

    try:
        await set_bot_presence(bot)
    except Exception:
        logger.exception("Gagal memperbarui presence bot.")

    if _ready_synced:
        logger.info("Inisialisasi on_ready sudah dilakukan sebelumnya.")
        return

    _ready_synced = True

    try:
        await sync_bot_guilds(bot)
        await sync_guild_keys(bot)
        await sync_all_members(bot)

        logger.info("Sinkronisasi guild dan member selesai.")

    except Exception:
        logger.exception("Gagal saat sinkronisasi guild/member.")
        _ready_synced = False
        return

    if bot.delete_task is None or bot.delete_task.done():
        bot.delete_task = asyncio.create_task(
            delete_checker(bot),
            name="growlink-delete-checker",
        )
        logger.info("Delete checker dimulai.")

# ======================
# GUILD EVENTS
# ======================

@bot.event
async def on_guild_join(guild: discord.Guild):
    logger.info(
        "Bot bergabung ke guild: %s (%s)",
        guild.name,
        guild.id,
    )

    try:
        await handle_guild_join(bot, guild)
        await sync_guild_members(guild)
    except Exception:
        logger.exception(
            "Gagal memproses guild baru: %s (%s)",
            guild.name,
            guild.id,
        )


@bot.event
async def on_guild_remove(guild: discord.Guild):
    logger.info(
        "Bot keluar dari guild: %s (%s)",
        guild.name,
        guild.id,
    )

    try:
        await handle_guild_remove(bot, guild)
    except Exception:
        logger.exception(
            "Gagal memproses guild yang ditinggalkan: %s",
            guild.id,
        )


# ======================
# MEMBER EVENTS
# ======================

@bot.event
async def on_member_join(member: discord.Member):
    try:
        await handle_member_join(member)
    except Exception:
        logger.exception(
            "Gagal memproses member baru: %s (%s)",
            member,
            member.id,
        )


# ======================
# MESSAGE EVENT
# ======================

@bot.event
async def on_message(message: discord.Message):
    try:
        await handle_message_create(bot, message)
    except Exception:
        logger.exception(
            "Gagal memproses pesan %s",
            message.id,
        )

    await bot.process_commands(message)


# ======================
# PREFIX COMMAND ERROR
# ======================

@bot.event
async def on_command_error(
    ctx: commands.Context,
    error: commands.CommandError,
):
    if isinstance(error, commands.CommandNotFound):
        return

    logger.error(
        "Prefix command error pada %s",
        ctx.command,
        exc_info=(type(error), error, error.__traceback__),
    )


# ======================
# START BOT
# ======================

if __name__ == "__main__":
    logger.info("Menjalankan GrowLink...")

    bot.run(
        DISCORD_TOKEN,
        log_level=logging.INFO,
    )
