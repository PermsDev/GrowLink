import asyncio
import discord

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from config.paths import RAINBOW_LINE_PATH
from services.api.Inbound.dependencies import verify_internal_api_token

from database.growlink.delete_queue_manager import (
    get_delete_queue_by_key,
    delete_queue_item,
)

from utils.moderation.delete_scheduler import register_delete


router = APIRouter(
    prefix="/internal/clash",
    tags=["Clash"],
    dependencies=[Depends(verify_internal_api_token)],
)

CLASH_QUEUE_KEY = "clash_view"
CLASH_DELETE_AFTER = 300

_channel_locks: dict[int, asyncio.Lock] = {}


class ClashDisplayRequest(BaseModel):
    action: str = Field(pattern="^(guide|information)$")
    guild_id: int = Field(gt=0)
    channel_id: int = Field(gt=0)
    user_id: int = Field(gt=0)


def get_channel_lock(channel_id: int) -> asyncio.Lock:
    if channel_id not in _channel_locks:
        _channel_locks[channel_id] = asyncio.Lock()

    return _channel_locks[channel_id]


async def remove_active_clash_view(channel):
    old_queue = await get_delete_queue_by_key(
        channel.id,
        CLASH_QUEUE_KEY,
    )

    if old_queue is None:
        return

    message_id = old_queue["message_id"]

    try:
        message = await channel.fetch_message(message_id)
        await message.delete()

    except discord.NotFound:
        pass

    except discord.Forbidden:
        raise HTTPException(
            status_code=403,
            detail="GrowLink bot does not have permission to delete the previous Clash view.",
        )

    except discord.HTTPException:
        raise HTTPException(
            status_code=502,
            detail="Failed to delete the previous Clash view.",
        )

    await delete_queue_item(message_id)


async def create_clash_view(action: str, owner_id: int):
    if action == "guide":
        from views.commands.clash.guide.view import ClashGuideView

        view = ClashGuideView(owner_id=owner_id)

    else:
        from views.commands.clash.information.view import ClashInformationView

        view = ClashInformationView(owner_id=owner_id)

    view.managed_by_api = True

    return view


@router.post("/display")
async def display_clash(
    data: ClashDisplayRequest,
    request: Request,
):
    bot = request.app.state.bot

    if not bot.is_ready():
        raise HTTPException(
            status_code=503,
            detail="GrowLink bot is not ready.",
        )

    guild = bot.get_guild(data.guild_id)

    if guild is None:
        raise HTTPException(
            status_code=404,
            detail="Guild not found.",
        )

    channel = guild.get_channel_or_thread(data.channel_id)

    if not isinstance(channel, (discord.TextChannel, discord.Thread)):
        raise HTTPException(
            status_code=404,
            detail="Text channel not found.",
        )

    async with get_channel_lock(channel.id):
        await remove_active_clash_view(channel)

        view = await create_clash_view(
            action=data.action,
            owner_id=data.user_id,
        )

        try:
            message = await channel.send(
                embed=view.embed,
                view=view,
                file=discord.File(
                    RAINBOW_LINE_PATH,
                    filename="GlowingRGBLine.gif",
                ),
                silent=True,
            )

            view.message = message

        except discord.Forbidden:
            raise HTTPException(
                status_code=403,
                detail="GrowLink bot does not have permission to send messages.",
            )

        except discord.HTTPException:
            raise HTTPException(
                status_code=502,
                detail="Failed to send Clash view.",
            )

        try:
            await register_delete(
                channel_id=channel.id,
                message_id=message.id,
                delete_after=CLASH_DELETE_AFTER,
                queue_key=CLASH_QUEUE_KEY,
            )

        except Exception:
            try:
                await message.delete()
            except discord.HTTPException:
                pass

            raise HTTPException(
                status_code=500,
                detail="Failed to register Clash view deletion queue.",
            )

    return {
        "success": True,
        "action": data.action,
        "guild_id": data.guild_id,
        "channel_id": data.channel_id,
        "message_id": message.id,
    }
