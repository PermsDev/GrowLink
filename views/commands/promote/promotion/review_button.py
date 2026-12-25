
import logging
import discord

from config.constants import FEATURE_PROMOTION, PROMOTE_CHANNEL_KEY
from database.growlink.feature_manager import (
    get_active_feature_guild_ids,
    deactivate_feature,
)
from database.growlink.setup_manager import get_channel_id
from database.growlink.webhook_manager import ensure_channel_webhook
from database.main.game_manager import get_game_value
from views.components.emoji.emoji_view import EmojiListView
from views.commands.promote.promotion.result_view import PromotionResultView
from utils.exceptions import (
    WebhookLimitReached,
    WebhookPermissionError,
    WebhookSendError,
)

logger = logging.getLogger(__name__)


async def send_promotion(
    webhook: discord.Webhook,
    webhook_view,
    bot_user: discord.ClientUser | None,
):
    return await webhook.send(
        view=webhook_view,
        username=bot_user.name if bot_user else "GrowLink",
        avatar_url=(
            bot_user.display_avatar.url
            if bot_user
            else discord.utils.MISSING
        ),
        allowed_mentions=discord.AllowedMentions.none(),
        wait=True,
    )


async def handle_webhook_failure(
    guild_id: int,
    channel: discord.TextChannel | None,
    title: str,
    description: str,
) -> None:
    disabled = False

    try:
        await deactivate_feature(
            guild_id=guild_id,
            feature_type=FEATURE_PROMOTION,
        )
        disabled = True

    except Exception:
        logger.exception(
            "Failed to disable Promote feature for guild %s.",
            guild_id,
        )

    if channel is None:
        return

    status = (
        "The Promote feature has been disabled for this server."
        if disabled
        else "GrowLink could not automatically disable the Promote feature. "
             "Please contact an administrator."
    )

    try:
        await channel.send(
            content=(
                "⚠️ **GrowLink — Promotion Issue**\n\n"
                f"**{title}**\n"
                f"{description}\n\n"
                f"{status}"
            ),
            allowed_mentions=discord.AllowedMentions.none(),
        )

    except discord.HTTPException:
        logger.exception(
            "Failed to send webhook failure notification "
            "to guild %s.",
            guild_id,
        )


class EmojiListButton(discord.ui.Button):

    def __init__(self):
        super().__init__(
            label="Use Emoji",
            emoji="🧩",
            style=discord.ButtonStyle.secondary,
            custom_id="growlink:promote:emoji_list",
        )

    async def callback(self, interaction: discord.Interaction):
        await interaction.response.send_message(
            view=EmojiListView(),
            ephemeral=True,
        )


class SubmitPromotionButton(discord.ui.Button):

    def __init__(self, promotion_view: discord.ui.LayoutView):
        super().__init__(
            label="Publish Promotion",
            emoji="📨",
            style=discord.ButtonStyle.success,
            disabled=(
                promotion_view.promote_type == "buying"
                and promotion_view.selected_duration is None
            ),
            custom_id="growlink:promote:submit",
        )

        self.promotion_view = promotion_view

    async def callback(self, interaction: discord.Interaction):
        view = self.promotion_view

        if interaction.guild is None:
            await interaction.response.send_message(
                "❌ Promotions can only be submitted from a server.",
                ephemeral=True,
            )
            return

        if len(view.description.split()) < 2:
            await interaction.response.send_message(
                "⚠️ Your promotion description is too short. "
                "Please edit it and provide at least 2 words.",
                ephemeral=True,
            )
            return

        if (
            view.promote_type == "buying"
            and view.selected_duration not in {
                "1h", "3h", "6h", "12h",
                "1d", "3d", "5d", "7d",
            }
        ):
            await interaction.response.send_message(
                "⚠️ Please select a valid promotion duration first.",
                ephemeral=True,
            )
            return

        self.disabled = True
        await interaction.response.edit_message(view=view)

        sent_count = 0

        try:
            from views.commands.promote.promotion.webhook.webhook_view import (
                PromotionWebhookView,
            )

            await get_game_value(
                user_id=interaction.user.id,
                game_key="growtopia",
            )

            bot = interaction.client
            bot_user = bot.user
            submitter = interaction.user

            guild_ids = await get_active_feature_guild_ids(
                FEATURE_PROMOTION
            )

            target_guild_count = len(guild_ids)
            promotion_date = discord.utils.utcnow()

            for guild_id in guild_ids:
                channel = None
                channel_id = None

                try:
                    channel_id = await get_channel_id(
                        guild_id=guild_id,
                        channel_key=PROMOTE_CHANNEL_KEY,
                    )

                    if channel_id is None:
                        logger.warning(
                            "Promotion channel is not configured "
                            "for guild %s. Disabling Promote.",
                            guild_id,
                        )

                        await handle_webhook_failure(
                            guild_id=guild_id,
                            channel=None,
                            title="Promotion Channel Not Configured",
                            description=(
                                "The promotion channel is missing "
                                "from this server's configuration."
                            ),
                        )
                        continue

                    channel_id = int(channel_id)
                    guild = bot.get_guild(guild_id)

                    if guild is None:
                        logger.warning(
                            "Guild %s is not available in bot cache.",
                            guild_id,
                        )
                        continue

                    channel = guild.get_channel(channel_id)

                    if channel is None:
                        try:
                            channel = await bot.fetch_channel(channel_id)

                        except discord.NotFound:
                            logger.warning(
                                "Promotion channel %s was deleted "
                                "in guild %s.",
                                channel_id,
                                guild_id,
                            )

                            await handle_webhook_failure(
                                guild_id=guild_id,
                                channel=None,
                                title="Promotion Channel Not Found",
                                description=(
                                    "The configured promotion channel "
                                    "could not be found. Please configure "
                                    "a valid channel again."
                                ),
                            )
                            continue

                        except discord.Forbidden:
                            logger.warning(
                                "No permission to access promotion channel "
                                "%s in guild %s.",
                                channel_id,
                                guild_id,
                            )

                            await handle_webhook_failure(
                                guild_id=guild_id,
                                channel=None,
                                title="Promotion Channel Access Denied",
                                description=(
                                    "GrowLink cannot access the configured "
                                    "promotion channel. Please check the "
                                    "bot's channel permissions."
                                ),
                            )
                            continue

                        except discord.HTTPException:
                            logger.exception(
                                "Failed to fetch promotion channel %s "
                                "in guild %s.",
                                channel_id,
                                guild_id,
                            )
                            continue

                    if not isinstance(channel, discord.TextChannel):
                        logger.warning(
                            "Promotion channel %s is not a text channel "
                            "in guild %s.",
                            channel_id,
                            guild_id,
                        )
                        continue

                    if channel.guild.id != guild_id:
                        logger.warning(
                            "Channel %s does not belong to guild %s.",
                            channel_id,
                            guild_id,
                        )
                        continue

                    webhook = await ensure_channel_webhook(
                        bot=bot,
                        channel=channel,
                    )

                    webhook_view = PromotionWebhookView(
                        promote_type=view.promote_type,
                        world_name=view.world_name,
                        description=view.description,
                        submitter=submitter,
                        target_guild_count=target_guild_count,
                        selected_duration=view.selected_duration,
                        promotion_date=promotion_date,
                    )

                    try:
                        webhook_message = await send_promotion(
                            webhook=webhook,
                            webhook_view=webhook_view,
                            bot_user=bot_user,
                        )

                    except discord.NotFound:
                        logger.warning(
                            "Webhook disappeared during delivery "
                            "in guild %s. Attempting recovery.",
                            guild_id,
                        )

                        webhook = await ensure_channel_webhook(
                            bot=bot,
                            channel=channel,
                        )

                        try:
                            webhook_message = await send_promotion(
                                webhook=webhook,
                                webhook_view=webhook_view,
                                bot_user=bot_user,
                            )

                        except discord.NotFound as error:
                            raise WebhookSendError(
                                "The replacement GrowLink webhook "
                                "could not be found during retry."
                            ) from error

                        except discord.Forbidden as error:
                            raise WebhookSendError(
                                "Discord rejected the replacement "
                                "webhook during retry."
                            ) from error

                    except discord.Forbidden as error:
                        raise WebhookSendError(
                            "Discord rejected the webhook request. "
                            "The webhook may be inaccessible or invalid."
                        ) from error

                    webhook_view.start_expiration(webhook_message)

                    sent_count += 1

                except WebhookLimitReached:
                    logger.warning(
                        "Webhook limit reached in guild %s, channel %s.",
                        guild_id,
                        channel_id,
                    )

                    await handle_webhook_failure(
                        guild_id=guild_id,
                        channel=channel,
                        title="Webhook Limit Reached",
                        description=(
                            "This channel has reached Discord's maximum "
                            "webhook limit (15). Remove an unused webhook "
                            "before enabling Promote again."
                        ),
                    )
                    continue

                except WebhookPermissionError as error:
                    logger.warning(
                        "Webhook permission failure in guild %s: %s",
                        guild_id,
                        error,
                    )

                    await handle_webhook_failure(
                        guild_id=guild_id,
                        channel=channel,
                        title="Webhook Permission Error",
                        description=(
                            f"{error}\n\n"
                            "Please check GrowLink's webhook permissions "
                            "and the saved webhook access."
                        ),
                    )
                    continue

                except WebhookSendError as error:
                    logger.warning(
                        "Webhook delivery failure in guild %s: %s",
                        guild_id,
                        error,
                    )

                    await handle_webhook_failure(
                        guild_id=guild_id,
                        channel=channel,
                        title="Webhook Delivery Failed",
                        description=str(error),
                    )
                    continue

                except discord.HTTPException:
                    logger.exception(
                        "Temporary Discord HTTP error sending promotion "
                        "to guild %s. Feature remains active.",
                        guild_id,
                    )
                    continue

                except (ValueError, TypeError):
                    logger.exception(
                        "Invalid promotion configuration for guild %s.",
                        guild_id,
                    )
                    continue

                except Exception:
                    logger.exception(
                        "Unexpected error sending promotion to guild %s.",
                        guild_id,
                    )
                    continue

        except Exception:
            logger.exception("Failed to process promotion submission.")

        await interaction.edit_original_response(
            view=PromotionResultView(success=sent_count > 0)
        )


class EditPromotionButton(discord.ui.Button):

    def __init__(self, promotion_view: discord.ui.LayoutView):
        super().__init__(
            label="Edit",
            emoji="✏️",
            style=discord.ButtonStyle.secondary,
            custom_id="growlink:promote:edit",
        )

        self.promotion_view = promotion_view

    async def callback(self, interaction: discord.Interaction):
        from views.commands.promote.category_modal import PromoteCategoryModal

        await interaction.response.send_modal(
            PromoteCategoryModal(
                promote_type=self.promotion_view.promote_type,
                review_view=self.promotion_view,
            )
        )
