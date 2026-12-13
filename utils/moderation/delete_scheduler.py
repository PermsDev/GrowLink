import time
import asyncio
import discord

from database.growlink.delete_queue_manager import (
    upsert_delete_queue,
    get_expired_delete_queue,
    delete_queue_item,
)
from utils.parse_duration import parse_duration


# =========================
# REGISTER MESSAGE DELETE
# =========================
async def register_delete(
    channel_id: int,
    message_id: int,
    delete_after,
    queue_key: str | None = None,
):
    if isinstance(delete_after, str):
        delete_after = parse_duration(delete_after)

    expire_time = time.time() + delete_after

    await upsert_delete_queue(
        channel_id,
        message_id,
        expire_time,
        queue_key,
    )


# =========================
# RESET DELETE TIMER
# =========================
async def reset_delete_timer(
    message_id: int,
    delete_after=300,
    queue_key: str | None = None,
):
    from database.growlink.delete_queue_manager import update_delete_queue

    if isinstance(delete_after, str):
        delete_after = parse_duration(delete_after)

    expire_time = time.time() + delete_after

    await update_delete_queue(
        message_id,
        expire_time,
        queue_key,
    )


# =========================
# DELETE CHECKER
# =========================
async def delete_checker(bot):
    await bot.wait_until_ready()

    while not bot.is_closed():
        now = time.time()

        expired_items = await get_expired_delete_queue(now)

        for item in expired_items:
            try:
                channel = await bot.fetch_channel(
                    item["channel_id"]
                )

                message = await channel.fetch_message(
                    item["message_id"]
                )

                await message.delete()

                await delete_queue_item(
                    item["message_id"]
                )

            except discord.NotFound:
                await delete_queue_item(
                    item["message_id"]
                )

            except Exception as e:
                print(e)

        await asyncio.sleep(60)
