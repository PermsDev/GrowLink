
import logging
import discord
import time

from config.constants import FEATURE_PROMOTION
from database.growlink.feature_manager import get_active_feature_guild_ids
from database.growlink.cooldown_manager import get_cooldown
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
            if interaction.guild is None:
                return

            active_guild_ids = await get_active_feature_guild_ids(
                FEATURE_PROMOTION
            )

            if interaction.guild.id not in active_guild_ids:
                await interaction.response.send_message(
                    f"{get_promotion_emoji('warning')} The Promote feature has been disabled for this server. "
                    "Please contact an administrator to re-enable it.",
                    ephemeral=True,
                )
                return

            remaining = await get_cooldown(
                user_id=interaction.user.id,
                cooldown_key="promote",
            )

            if remaining is not None:
                hours, remainder = divmod(remaining, 3600)
                minutes, seconds = divmod(remainder, 60)

                await interaction.response.send_message(
                    f"{get_promotion_emoji('warning')} You are currently on cooldown. "
                    f"Please try again in **{hours}h {minutes}m {seconds}s**.",
                    ephemeral=True,
                )
                return

            selected_value = self.values[0]

            modal = PromoteCategoryModal(
                promote_type=selected_value
            )

            await interaction.response.send_modal(modal)

        except discord.HTTPException:
            logger.exception(
                "[Promote] Failed after %.3fs",
                time.monotonic() - started,
            )


class PromoteSelectView(discord.ui.View):

    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(PromoteSelect())
