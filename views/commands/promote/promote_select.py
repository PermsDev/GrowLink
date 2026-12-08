
import logging
import discord
import time

from views.commands.promote.utils import get_promotion_emoji
from views.commands.promote.category_modal import PromoteCategoryModal

logger = logging.getLogger(__name__)


class PromoteSelect(discord.ui.Select):

    def __init__(self):
        options = [
            discord.SelectOption(
                label="Selling Block / Item",
                description="Promote blocks or items you want to sell.",
                value="selling",
                emoji=get_promotion_emoji("selling"),
            ),
            discord.SelectOption(
                label="Buying Block / Item",
                description="Find blocks or items you want to buy.",
                value="buying",
                emoji=get_promotion_emoji("buying"),
            ),
            discord.SelectOption(
                label="Promote Jasa / Service",
                description="Promote your services or offered jobs.",
                value="service",
                emoji=get_promotion_emoji("service"),
            ),
            discord.SelectOption(
                label="Promote World",
                description="Promote your Growtopia world.",
                value="world",
                emoji=get_promotion_emoji("world"),
            ),
        ]

        super().__init__(
            placeholder="Select a promotion category...",
            min_values=1,
            max_values=1,
            options=options,
            custom_id="growlink:promote:select",
        )

    async def callback(self, interaction: discord.Interaction):

        started = time.monotonic()

        try:
            selected_value = self.values[0]

            modal = PromoteCategoryModal(
                promote_type=selected_value
            )

            await interaction.response.send_modal(modal)

        except discord.HTTPException:
            logger.exception(
                f"[Promote] Failed after "
                f"{time.monotonic() - started:.3f}s"
            )


class PromoteSelectView(discord.ui.View):

    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(PromoteSelect())
