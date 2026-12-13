import discord

from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel, Field

from config.paths import RAINBOW_LINE_PATH
from services.api.dependencies import verify_internal_api_token


router = APIRouter(
    prefix="/internal/clash",
    tags=["Clash"],
    dependencies=[Depends(verify_internal_api_token)],
)


class ClashDisplayRequest(BaseModel):
    action: str = Field(pattern="^(guide|information)$")
    guild_id: int = Field(gt=0)
    channel_id: int = Field(gt=0)
    user_id: int = Field(gt=0)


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

    if data.action == "guide":
        from views.commands.clash.guide.view import ClashGuideView

        view = ClashGuideView(owner_id=data.user_id)

    else:
        from views.commands.clash.information.view import ClashInformationView

        view = ClashInformationView(owner_id=data.user_id)

    try:
        message = await channel.send(
            embed=view.embed,
            view=view,
            file=discord.File(
                RAINBOW_LINE_PATH,
                filename="GlowingRGBLine.gif",
            ),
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

    return {
        "success": True,
        "action": data.action,
        "guild_id": data.guild_id,
        "channel_id": data.channel_id,
        "message_id": message.id,
    }