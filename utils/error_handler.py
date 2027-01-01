import discord

from database.growlink.emoji_manager import get_emoji
from utils.exceptions import (
    WebhookLimitReached,
    WebhookPermissionError,
    WebhookDeleteError,
    WebhookSendError,
    IntroductionPermissionError,
    PromotePermissionError
)


def get_error_message(error: Exception) -> str:

    if isinstance(error, (
        WebhookLimitReached,
        WebhookPermissionError,
        WebhookDeleteError,
        WebhookSendError,
    )):
        return f"❌ {error}"

    if isinstance(error, discord.Forbidden):
        return (
            "❌ The bot does not have sufficient permissions "
            "to perform this action."
        )

    if isinstance(error, discord.NotFound):
        return (
            "❌ The requested Discord resource could not be found."
        )

    if isinstance(error, discord.HTTPException):
        return (
            "❌ Discord encountered an error while processing "
            "this request. Please try again later."
        )
        
    if isinstance(error, IntroductionPermissionError):
        permissions = []
            
        for index, (category, items) in enumerate(error.permissions.items()):
            if index > 0:
                permissions.append("")

            permissions.append(f"**{category}:**")

            for name, has_permission in items.items():
                emoji = get_emoji("Check") if has_permission else get_emoji("Cross")
                permissions.append(f"{emoji} {name}")

                if (
                    category == "Channel Permissions"
                    and name == "View Channel"
                    and not has_permission
                ):
                    permissions.append(
                        f"-# Add {error.bot_role.mention} to {error.channel.mention}'s "
                        "permissions and enable `View Channel`.\n"
                    )

        return (
            f"{get_emoji('warning')} **Introduction Setup Failed**\n\n"
            + "\n".join(permissions)
            + "\n\nPlease grant the missing permissions and try again."
        )
        
    if isinstance(error, PromotePermissionError):
        permissions = []
            
        for index, (category, items) in enumerate(error.permissions.items()):
            if index > 0:
                permissions.append("")

            permissions.append(f"**{category}:**")

            for name, has_permission in items.items():
                emoji = (
                    get_emoji("Check")
                    if has_permission
                    else get_emoji("Cross")
                )
                permissions.append(f"{emoji} {name}")

                if (
                    category == "Channel Permissions"
                    and name == "View Channel"
                    and not has_permission
                ):
                    permissions.append(
                        f"-# Add {error.bot_role.mention} to {error.channel.mention}'s "
                        "permissions and enable `View Channel`.\n"
                    )

        return (
            f"{get_emoji('warning')} **Promote Setup Failed**\n\n"
            + "\n".join(permissions)
            + "\n\nPlease grant the missing permissions and try again."
        )
    
    return (
        "❌ An unexpected error occurred. "
        "Please check the bot logs."
    )