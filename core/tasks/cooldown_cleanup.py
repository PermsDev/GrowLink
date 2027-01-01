
import logging

from discord.ext import tasks

from database.growlink.cooldown_manager import cleanup_cooldowns

logger = logging.getLogger(__name__)


@tasks.loop(hours=1)
async def cooldown_cleanup_task():
    try:
        deleted = await cleanup_cooldowns()

        if deleted > 0:
            logger.info(
                "[Cooldown] Cleaned up %s expired cooldown(s).",
                deleted
            )

    except Exception:
        logger.exception(
            "[Cooldown] Failed to clean up expired cooldowns."
        )


async def start_cooldown_cleanup(bot):
    await bot.wait_until_ready()

    await cooldown_cleanup_task()
    cooldown_cleanup_task.start()


def stop_cooldown_cleanup():
    if cooldown_cleanup_task.is_running():
        cooldown_cleanup_task.cancel()
