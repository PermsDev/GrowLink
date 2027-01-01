import uuid

import discord

from config.constants import FEATURE_PROMOTION
from database.growlink.feature_manager import get_active_feature_guild_ids
from views.commands.promote.promotion.view_panel import (
    create_promotion_view_panel,
)
from views.commands.promote.promotion.duration_select import (
    PromotionDurationSelect
)
from views.commands.promote.promotion.review_button import (
    EditPromotionButton,
    SubmitPromotionButton,
    EmojiListButton,
)


class PromotionReviewView(discord.ui.LayoutView):

    def __init__(
        self,
        promote_type: str,
        world_name: str,
        description: str,
        submitter: discord.abc.User,
        target_guild_count: int = 0,
    ):
        print("[INIT] Initializing PromotionReviewView...")
        super().__init__(timeout=900)

        self.promote_type = promote_type
        self.world_name = world_name
        self.description = description
        self.submitter = submitter
        self.target_guild_count = target_guild_count
        self.review_message = None
        self.selected_duration = None
        self.view_key = uuid.uuid4().hex[:12]

        self.build_view()
        print(
            f"[REVIEW CREATED] "
            f"view={id(self)} "
            f"description={self.description}"
        )

    @classmethod
    async def create(
        cls,
        promote_type: str,
        world_name: str,
        description: str,
        submitter: discord.abc.User,
    ):
        print("[CREATE] Creating new promotion review...")
        guild_ids = await get_active_feature_guild_ids(
            FEATURE_PROMOTION
        )

        return cls(
            promote_type=promote_type,
            world_name=world_name,
            description=description,
            submitter=submitter,
            target_guild_count=len(guild_ids),
        )

    def build_view(self):
        self.clear_items()

        if len(self.description.split()) < 2:
            self.add_item(
                discord.ui.TextDisplay(
                    "⚠️ **Description Too Short**\n"
                    "Your promotion description must contain at least "
                    "2 words. Please edit it before submitting."
                )
            )

        self.add_item(
            create_promotion_view_panel(
                promote_type=self.promote_type,
                world_name=self.world_name,
                description=self.description,
                submitter=self.submitter,
                target_guild_count=self.target_guild_count,
                selected_duration=self.selected_duration,
            )
        )

        if self.promote_type == "buying":
            self.add_item(
                discord.ui.ActionRow(
                    PromotionDurationSelect(self)
                )
            )

        self.add_item(
            discord.ui.ActionRow(
                EditPromotionButton(self),
                SubmitPromotionButton(self),
            )
        )

        self.add_item(
            discord.ui.ActionRow(
                EmojiListButton()
            )
        )

    async def update_review(
        self,
        promote_type: str | None = None,
        world_name: str = "",
        description: str = "",
    ):
        if promote_type is not None:
            self.promote_type = promote_type

        self.world_name = world_name
        self.description = description

        if self.promote_type != "buying":
            self.selected_duration = None

        self.build_view()

        if self.review_message:
            await self.review_message.edit(view=self)