
import re

import discord

from views.commands.promote.promotion.review_view import PromotionReviewView
from services.emoji.emoji_parser import parse_emojis
from views.commands.promote.utils import PROMOTE_TITLES


class PromoteCategoryModal(discord.ui.Modal):

    def __init__(
        self,
        promote_type: str,
        review_view: PromotionReviewView | None = None,
    ):
        if promote_type not in PROMOTE_TITLES:
            raise ValueError(
                f"Invalid promotion type: {promote_type}"
            )

        super().__init__(
            title=PROMOTE_TITLES[promote_type]
        )

        self.promote_type = promote_type
        self.review_view = review_view

        self.world_name = None

        if promote_type in ("selling", "world"):
            self.world_name = discord.ui.TextInput(
                label="World Name",
                placeholder="Enter the world name...",
                required=True,
                max_length=100,
                default=(
                    review_view.world_name
                    if review_view else ""
                ),
            )

            self.add_item(self.world_name)

        self.description = discord.ui.TextInput(
            label="Description",
            placeholder="Describe what you want to promote...",
            style=discord.TextStyle.paragraph,
            required=True,
            max_length=2000,
            default=(
                review_view.description
                if review_view else ""
            ),
        )

        self.add_item(self.description)

    async def on_submit(
        self,
        interaction: discord.Interaction,
    ):
        world_name = ""

        if self.world_name:
            world_name = re.sub(
                r"[^a-zA-Z0-9]",
                "",
                self.world_name.value,
            )

            if not world_name:
                await interaction.response.send_message(
                    "World name must contain at least one letter or number.",
                    ephemeral=True,
                )
                return

        description = parse_emojis(
            self.description.value.strip()
        )

        if self.review_view:
            await interaction.response.defer()

            await self.review_view.update_review(
                promote_type=self.promote_type,
                world_name=world_name,
                description=description,
            )
            return

        view = await PromotionReviewView.create(
            promote_type=self.promote_type,
            world_name=world_name,
            description=description,
            submitter=interaction.user,
        )

        await interaction.response.send_message(
            view=view,
            ephemeral=True,
        )

        view.review_message = await interaction.original_response()
