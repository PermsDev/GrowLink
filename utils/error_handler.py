from utils.exceptions import WebhookLimitReached


def get_error_message(error: Exception) -> str:
    if isinstance(error, WebhookLimitReached):
        return f"❌ {error}"

    return (
        "❌ An unexpected error occurred. "
        "Please check the bot logs."
    )