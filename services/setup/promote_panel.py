
import discord
import logging

logger = logging.getLogger(__name__)

from config.constants import (
    PROMOTE_CHANNEL_KEY,
    FEATURE_PROMOTION,
)
from database.growlink.setup_manager import (
    get_setup,
    upsert_setup,
)
from database.growlink.feature_manager import deactivate_feature
from database.growlink.webhook_manager import replace_channel_webhook
from utils.exceptions import (
    WebhookLimitReached,
    WebhookPermissionError,
    WebhookSendError,
    PromotePermissionError,
)
from views.commands.promote.promote_view import PromoteView


async def create_promote_panel(
    bot: discord.Client,
    guild: discord.Guild,
    channel: discord.TextChannel,
) -> discord.Message:

    if channel.guild.id != guild.id:
        raise ValueError("Channel does not belong to this guild.")

    bot_member = guild.me
    guild_permissions = bot_member.guild_permissions
    channel_permissions = channel.permissions_for(bot_member)

    required_permissions = {
        "Channel Permissions": {
            "View Channel": channel_permissions.view_channel,
        },
        "Bot Permissions": {
            "View Channel": guild_permissions.view_channel,
            "Manage Webhooks": guild_permissions.manage_webhooks,
            "Read Message History": guild_permissions.read_message_history,
            "Manage Roles": guild_permissions.manage_roles,
        },
    }

    if any(
        not has_permission
        for category in required_permissions.values()
        for has_permission in category.values()
    ):
        raise PromotePermissionError(
            required_permissions,
            bot_role=bot_member.top_role,
            channel=channel,
        )

    await channel.set_permissions(
        bot_member.top_role,
        view_channel=True,
        send_messages=True,
        manage_webhooks=True,
        read_message_history=True,
    )

    channel_permissions = channel.permissions_for(bot_member)

    channel_required_permissions = {
        "Channel Permissions": {
            "View Channel": channel_permissions.view_channel,
            "Send Messages": channel_permissions.send_messages,
            "Manage Webhooks": channel_permissions.manage_webhooks,
            "Read Message History": channel_permissions.read_message_history,
        },
    }

    if not all(channel_required_permissions["Channel Permissions"].values()):
        raise PromotePermissionError(
            channel_required_permissions,
            bot_role=bot_member.top_role,
            channel=channel,
        )

    previous_setup = await get_setup(
        guild_id=guild.id,
        channel_key=PROMOTE_CHANNEL_KEY,
    )

    try:
        webhook = await replace_channel_webhook(
            bot=bot,
            channel=channel,
        )

    except WebhookLimitReached:
        logger.error(
            "[Promote Panel] Webhook limit (15) reached in guild %s (%s), channel %s.",
            guild.name,
            guild.id,
            channel.id,
        )

        await deactivate_feature(
            guild_id=guild.id,
            feature_type=FEATURE_PROMOTION,
        )
        raise

    except WebhookPermissionError:
        logger.error(
            "[Promote Panel] Webhook permission denied in guild %s (%s), channel %s.",
            guild.name,
            guild.id,
            channel.id,
        )

        await deactivate_feature(
            guild_id=guild.id,
            feature_type=FEATURE_PROMOTION,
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

    except discord.Forbidden as error:
        logger.error(
            "[Promote Panel] Permission denied while sending panel."
        )

        await deactivate_feature(
            guild_id=guild.id,
            feature_type=FEATURE_PROMOTION,
        )

        raise WebhookSendError(
            "Failed to send the Promote panel through the webhook."
        ) from error

    except discord.HTTPException as error:
        logger.error(
            "[Promote Panel] Failed to send Promote panel.",
            exc_info=True,
        )

        raise WebhookSendError(
            "Discord encountered an error while sending the Promote panel."
        ) from error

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

        try:
            await message.delete()
        except discord.HTTPException:
            pass

        raise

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

                except discord.HTTPException:
                    logger.warning(
                        "[Promote Panel] Failed to delete previous panel.",
                        exc_info=True,
                    )

    return message
