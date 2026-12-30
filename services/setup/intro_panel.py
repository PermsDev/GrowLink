
import discord

from config.constants import INTRO_CHANNEL_KEY
from database.growlink.setup_manager import (
    get_setup,
    upsert_setup,
)
from utils.exceptions import IntroductionPermissionError
from views.commands.introduction.introduction_view import IntroductionView


async def create_intro_panel(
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
        "Server Permissions (Bot Role)": {
            "View Channel": guild_permissions.view_channel,
            "Read Message History": guild_permissions.read_message_history,
            "Manage Roles": guild_permissions.manage_roles,
            "Manage Nicknames": guild_permissions.manage_nicknames,
        },
    }

    if any(
        not has_permission
        for category in required_permissions.values()
        for has_permission in category.values()
    ):
        raise IntroductionPermissionError(
            required_permissions,
            bot_name=bot_member.name,
        )

    await channel.set_permissions(
        bot_member.top_role,
        view_channel=True,
        send_messages=True,
        read_message_history=True,
    )

    channel_permissions = channel.permissions_for(bot_member)

    channel_required_permissions = {
        "Channel Permissions": {
            "View Channel": channel_permissions.view_channel,
            "Send Messages": channel_permissions.send_messages,
            "Read Message History": channel_permissions.read_message_history,
        },
    }

    if not all(channel_required_permissions["Channel Permissions"].values()):
        raise IntroductionPermissionError(
            channel_required_permissions,
            bot_name=bot_member.name,
        )

    previous_setup = await get_setup(
        guild_id=guild.id,
        channel_key=INTRO_CHANNEL_KEY,
    )

    message = await channel.send(
        embed=IntroductionView.get_embed(),
        view=IntroductionView(),
    )

    try:
        await upsert_setup(
            guild_id=guild.id,
            channel_key=INTRO_CHANNEL_KEY,
            channel_id=channel.id,
            panel_message=message.id,
        )
    except Exception:
        try:
            await message.delete()
        except discord.HTTPException:
            pass
        raise

    if previous_setup is not None:
        previous_channel_id = previous_setup["channel_id"]
        previous_message_id = previous_setup["panel_message"]

        if previous_message_id is not None:
            previous_channel = guild.get_channel(previous_channel_id)

            if previous_channel is not None:
                try:
                    previous_message = await previous_channel.fetch_message(
                        previous_message_id
                    )
                    await previous_message.delete()
                except discord.NotFound:
                    pass
                except discord.Forbidden:
                    pass
                except discord.HTTPException:
                    pass

    return message


# def get_roles_above_bot(guild: discord.Guild) -> tuple[int, int]:
#     bot_role = guild.me.top_role

#     higher_roles = [
#         role
#         for role in guild.roles
#         if role > bot_role
#         and not role.managed
#     ]

#     higher_members = {
#         member.id
#         for member in guild.members
#         if member.id != guild.owner_id
#         and not member.bot
#         and member.top_role > bot_role
#     }

#     return len(higher_roles), len(higher_members)

def get_higher_roles(guild: discord.Guild) -> list[discord.Role]:
    bot_role = guild.me.top_role

    return sorted(
        [
            role
            for role in guild.roles
            if role > bot_role and not role.managed
        ],
        reverse=True,
    )


def get_roles_above_bot(guild: discord.Guild) -> tuple[int, int]:
    higher_roles = get_higher_roles(guild)
    bot_role = guild.me.top_role

    higher_members = {
        member.id
        for member in guild.members
        if member.id != guild.owner_id
        and not member.bot
        and member.top_role > bot_role
    }

    return len(higher_roles), len(higher_members)