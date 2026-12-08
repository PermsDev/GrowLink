
import discord

from datetime import datetime, timedelta

from database.growlink.emoji_manager import get_emoji
from views.commands.promote.promotion.dm_user.dm_user_button import (
    PromoteDMUserButton,
)
from views.commands.promote.utils import (
    get_promotion_emoji,
    DURATION_LABELS,
)


DURATION_TIMEDELTAS = {
    "1h": timedelta(hours=1),
    "3h": timedelta(hours=3),
    "6h": timedelta(hours=6),
    "12h": timedelta(hours=12),
    "1d": timedelta(days=1),
    "3d": timedelta(days=3),
    "5d": timedelta(days=5),
    "7d": timedelta(days=7),
}

def create_promotion_view_panel(
    promote_type: str,
    world_name: str,
    description: str,
    submitter: discord.abc.User,
    target_guild_count: int,
    selected_duration: str | None = None,
    promotion_date: datetime | None = None,
    title: str = "Review Promotion",
    is_promote_review: bool = True,
):
    if promotion_date is None:
        promotion_date = discord.utils.utcnow()

    if not is_promote_review:
        container_items = [
            discord.ui.Section(
                discord.ui.TextDisplay(
                    f"# {get_promotion_emoji(promote_type)} {title}"
                ),
                accessory=PromoteDMUserButton(
                    submitter_id=submitter.id,
                    promote_type=promote_type,
                    promotion_date=promotion_date,
                ),
            ),
            discord.ui.Separator(visible=True),
        ]
    else:
        container_items = [
            discord.ui.TextDisplay(
                f"# {get_promotion_emoji(promote_type)} {title}"
            ),
            discord.ui.Separator(visible=True),
        ]

    if world_name and world_name.strip():
        container_items.extend([
            discord.ui.TextDisplay(
                f"**{get_emoji('globe')} WORLD AT:** "
                f"`{world_name.strip().upper()}`"
            ),
            discord.ui.Separator(visible=True),
        ])

    if promote_type == "buying":
        if is_promote_review:
            deadline = DURATION_LABELS.get(
                selected_duration,
                f"Please select a duration first. {get_emoji('warning')}"
            )
        else:
            duration = DURATION_TIMEDELTAS.get(selected_duration)

            if duration is not None:
                deadline_timestamp = int(
                    (promotion_date + duration).timestamp()
                )

                deadline = f"<t:{deadline_timestamp}:R>"
            else:
                deadline = (
                    f"Invalid promotion duration. {get_emoji('warning')}"
                )

        container_items.extend([
            discord.ui.TextDisplay(
                f"{get_emoji('WallClock')} **Buyer Deadline:** {deadline}"
            ),
            discord.ui.Separator(visible=True),
        ])

    container_items.extend([
        discord.ui.TextDisplay(description),
        discord.ui.Separator(visible=True),
        discord.ui.TextDisplay(
            f"-# {get_emoji('Edit')} Submitted by **{submitter}** || "
            f"{get_emoji('discord')} {target_guild_count} Servers"
        ),
    ])

    return discord.ui.Container(
        *container_items,
        accent_colour=discord.Color.green(),
    )
