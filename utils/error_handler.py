# from utils.exceptions import WebhookLimitReached


# def get_error_message(error: Exception) -> str:
#     if isinstance(error, WebhookLimitReached):
#         return f"❌ {error}"

#     return (
#         "❌ An unexpected error occurred. "
#         "Please check the bot logs."
#     )

import discord

from utils.exceptions import (
    WebhookLimitReached,
    WebhookPermissionError,
    WebhookDeleteError,
    WebhookSendError,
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

    return (
        "❌ An unexpected error occurred. "
        "Please check the bot logs."
    )