
import discord
import logging
from asyncmy.cursors import DictCursor

from database.database import get_grow_pool as get_pool
from utils.exceptions import (
    WebhookLimitReached,
    WebhookPermissionError,
    WebhookDeleteError,
)

logger = logging.getLogger(__name__)


async def get_webhook_by_channel(channel_id: int) -> dict | None:
    pool = get_pool()

    async with pool.acquire() as conn:
        async with conn.cursor(DictCursor) as cursor:
            await cursor.execute(
                """
                SELECT id, guild_id, channel_id, webhook_id,
                       webhook_token, created_at, updated_at
                FROM gl_webhooks
                WHERE channel_id = %s
                LIMIT 1
                """,
                (channel_id,),
            )
            return await cursor.fetchone()


async def save_webhook(
    guild_id: int,
    channel_id: int,
    webhook: discord.Webhook,
) -> None:
    if not webhook.token:
        raise ValueError("Webhook token is unavailable.")

    pool = get_pool()

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                """
                INSERT INTO gl_webhooks (
                    guild_id,
                    channel_id,
                    webhook_id,
                    webhook_token
                )
                VALUES (%s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE
                    guild_id = VALUES(guild_id),
                    webhook_id = VALUES(webhook_id),
                    webhook_token = VALUES(webhook_token)
                """,
                (
                    guild_id,
                    channel_id,
                    webhook.id,
                    webhook.token,
                ),
            )
        await conn.commit()


async def create_channel_webhook(
    channel: discord.TextChannel,
    reason: str,
) -> discord.Webhook:
    try:
        return await channel.create_webhook(
            name="GrowLink",
            reason=reason,
        )

    except discord.Forbidden as error:
        raise WebhookPermissionError(
            "Unable to Create Webhook\n\n"
            "GrowLink cannot create a webhook because this channel "
            "may be denying the bot's **Manage Webhooks** permission.\n"
            "Please check the channel permissions and allow GrowLink "
            "to manage webhooks."
        ) from error

    except discord.HTTPException as error:
        if error.code == 30007:
            raise WebhookLimitReached() from error

        raise


async def replace_channel_webhook(
    bot: discord.Client,
    channel: discord.TextChannel,
) -> discord.Webhook:
    if channel.guild is None:
        raise ValueError("The channel must belong to a guild.")

    saved = await get_webhook_by_channel(channel.id)

    if saved and saved["webhook_id"]:
        old_webhook_id = int(saved["webhook_id"])

        try:
            existing_webhooks = await channel.webhooks()

        except discord.Forbidden as error:
            raise WebhookPermissionError(
                "The bot needs the **Manage Webhooks** permission "
                "to access channel webhooks."
            ) from error

        old_webhook = next(
            (
                webhook
                for webhook in existing_webhooks
                if webhook.id == old_webhook_id
            ),
            None,
        )

        if old_webhook:
            try:
                await old_webhook.delete(
                    reason="Replace GrowLink webhook during Promote setup"
                )

            except discord.NotFound:
                pass

            except discord.Forbidden as error:
                raise WebhookDeleteError(
                    "The bot does not have permission to delete "
                    "the existing GrowLink webhook."
                ) from error

        # Hapus record lama, baik webhook masih ada maupun sudah hilang.
        await delete_webhook_by_channel(channel.id)

    webhook = await create_channel_webhook(
        channel=channel,
        reason="Create new GrowLink webhook during Promote setup",
    )

    await save_webhook(
        guild_id=channel.guild.id,
        channel_id=channel.id,
        webhook=webhook,
    )

    return webhook


async def ensure_channel_webhook(
    bot: discord.Client,
    channel: discord.TextChannel,
) -> discord.Webhook:
    if channel.guild is None:
        raise ValueError("The channel must belong to a guild.")

    saved = await get_webhook_by_channel(channel.id)

    if saved:
        webhook_id = saved["webhook_id"]
        webhook_token = saved["webhook_token"]

        if webhook_id and webhook_token:
            webhook_url = (
                f"https://discord.com/api/webhooks/"
                f"{webhook_id}/{webhook_token}"
            )

            webhook = discord.Webhook.from_url(
                webhook_url,
                client=bot,
            )

            try:
                await webhook.fetch()
                return webhook

            except discord.NotFound:
                logger.warning(
                    "Saved webhook %s in channel %s no longer exists. "
                    "Creating a replacement.",
                    webhook_id,
                    channel.id,
                )

            except discord.Forbidden as error:
                raise WebhookPermissionError(
                    "Unable to access the saved GrowLink webhook."
                ) from error

    webhook = await create_channel_webhook(
        channel=channel,
        reason="Create or refresh GrowLink channel webhook",
    )

    await save_webhook(
        guild_id=channel.guild.id,
        channel_id=channel.id,
        webhook=webhook,
    )

    return webhook

async def delete_webhook_by_channel(channel_id: int) -> None:
    pool = get_pool()

    async with pool.acquire() as conn:
        async with conn.cursor() as cursor:
            await cursor.execute(
                """
                DELETE FROM gl_webhooks
                WHERE channel_id = %s
                """,
                (channel_id,),
            )
        await conn.commit()
        
