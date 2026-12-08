
import discord

from datetime import datetime

from views.commands.promote.promote_select import PromoteSelect
from views.commands.promote.promotion.review_button import EmojiListButton
from views.commands.promote.promotion.view_panel import (
    create_promotion_view_panel,
)
from views.commands.promote.promote_buttons import (
    PromoteGuideButton,
    PromoteInformationButton,
)
from views.commands.promote.promotion.dm_user.dm_user_button import (
    PromoteDMUserButton,
)


class PromotionWebhookView(discord.ui.LayoutView):

    def __init__(
        self,
        promote_type: str,
        world_name: str,
        description: str,
        submitter: discord.abc.User,
        target_guild_count: int = 0,
        selected_duration: str | None = None,
        promotion_date: datetime | None = None,
    ):
        super().__init__(timeout=None)

        self.promotion_date = (
            promotion_date or discord.utils.utcnow()
        )

        self.add_item(
            create_promotion_view_panel(
                promote_type=promote_type,
                world_name=world_name,
                description=description,
                submitter=submitter,
                target_guild_count=target_guild_count,
                selected_duration=selected_duration,
                promotion_date=self.promotion_date,
                title="GrowLink Promotion",
                is_promote_review=False,
            )
        )

        self.add_item(
            discord.ui.ActionRow(
                PromoteSelect()
            )
        )

        self.add_item(
            discord.ui.ActionRow(
                PromoteInformationButton(),
                EmojiListButton(),
                PromoteGuideButton(),
            )
        )

        self.dm_button = next(
            (
                item
                for item in self.walk_children()
                if isinstance(item, PromoteDMUserButton)
            ),
            None,
        )

    def start_expiration(
        self,
        message: discord.WebhookMessage,
    ):

        if self.dm_button:
            self.dm_button.start_expiration(message)
