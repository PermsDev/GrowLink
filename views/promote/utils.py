
from database.growlink.emoji_manager import get_emoji


PROMOTION_EMOJIS = {
    "selling": "DigiVend",
    "buying": "WL",
    "service": "Megaphone",
    "world": "world",
}

PROMOTE_TITLES = {
    "selling": "Selling Block / Item",
    "buying": "Buying Block / Item",
    "service": "Promote Jasa / Service",
    "world": "Promote World",
}

DURATION_LABELS = {
    "1h": "1 Hour",
    "3h": "3 Hours",
    "6h": "6 Hours",
    "12h": "12 Hours",
    "1d": "1 Day",
    "3d": "3 Days",
    "5d": "5 Days",
    "7d": "7 Days",
}


def get_promotion_emoji(promote_type: str) -> str:
    emoji_key = PROMOTION_EMOJIS.get(promote_type)

    if emoji_key is None:
        return ""

    return get_emoji(emoji_key)
