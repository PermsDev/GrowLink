import discord
import logging

logger = logging.getLogger(__name__)

from config.constants import PROMOTE_CHANNEL_KEY
from database.growlink.setup_manager import (
    get_setup,
    upsert_setup,
)
from database.growlink.webhook_manager import (
    replace_channel_webhook,
)
from views.commands.promote.promote_view import PromoteView


async def create_promote_panel(
    bot: discord.Client,
    guild: discord.Guild,
    channel: discord.TextChannel,
) -> discord.Message:
    if channel.guild.id != guild.id:
        raise ValueError("Channel does not belong to this guild.")

    previous_setup = await get_setup(
        guild_id=guild.id,
        channel_key=PROMOTE_CHANNEL_KEY,
    )

    if previous_setup is not None:
        previous_channel_id = int(previous_setup["channel_id"])
        previous_message_id = previous_setup["panel_message"]

        if previous_message_id is not None:
            previous_channel = guild.get_channel(previous_channel_id)

            if previous_channel is None:
                try:
                    fetched_channel = await bot.fetch_channel(
                        previous_channel_id
                    )
                    if (
                        isinstance(fetched_channel, discord.TextChannel)
                        and fetched_channel.guild.id == guild.id
                    ):
                        previous_channel = fetched_channel
                except (
                    discord.NotFound,
                    discord.Forbidden,
                ):
                    previous_channel = None

            if isinstance(previous_channel, discord.TextChannel):
                try:
                    previous_message = await previous_channel.fetch_message(
                        int(previous_message_id)
                    )
                    await previous_message.delete()

                except (
                    discord.NotFound,
                    discord.Forbidden,
                ):
                    pass

    # Menambahkan try-except untuk menangani kemungkinan kegagalan saat mengganti webhook saluran
    try:
        webhook = await replace_channel_webhook(
            bot=bot,
            channel=channel,
        )

    except discord.HTTPException as error:
        if error.code == 30007:
            logger.error(
                "[Promote Panel] Channel has reached the maximum "
                "webhook limit (15). Channel ID: %s",
                channel.id,
            )

            raise RuntimeError(
                "This channel has reached the maximum webhook limit (15). "
                "Please remove an unused webhook and try again."
            ) from error

        logger.exception(
            "[Promote Panel] Failed to replace channel webhook."
        )
        raise

    bot_user = bot.user

    try:
        message = await webhook.send(
            view=PromoteView(),
            username=bot_user.name if bot_user else "GrowLink",
            avatar_url=(
                bot_user.display_avatar.url
                if bot_user
                else discord.utils.MISSING
            ),
            allowed_mentions=discord.AllowedMentions.none(),
            wait=True,
        )
    except discord.HTTPException:
        logger.exception(
            "[Promote Panel] Failed to send Promote panel."
        )
        raise

    try:
        await upsert_setup(
            guild_id=guild.id,
            channel_key=PROMOTE_CHANNEL_KEY,
            channel_id=channel.id,
            panel_message=message.id,
        )
    except Exception:
        logger.exception(
            "[Promote Panel] Failed to save setup."
        )
        raise

    return message
