import logging
import time

import discord

from database.growlink.emoji_manager import get_emoji
from views.promote.promotion.promotion_modal import PromoteModal
from views.promote.info.views import PromoteInformationView
from views.promote.guide.views import PromoteGuideView

logger = logging.getLogger(__name__)


class PromoteButton(discord.ui.Button):
    def __init__(self):
        super().__init__(
            label="Promote Item / World",
            emoji=get_emoji("Megaphone"),
            style=discord.ButtonStyle.success,
            custom_id="growlink:promote:start",
        )
    async def callback(self, interaction: discord.Interaction):
        started = time.monotonic()

        try:
            modal = PromoteModal()
            await interaction.response.send_modal(modal)

        except discord.HTTPException:
            logger.exception(
                f"[Promote] Failed after "
                f"{time.monotonic() - started:.3f}s"
            )

class PromoteInformationButton(discord.ui.Button):
    def __init__(self):
        super().__init__(
            label="Information",
            emoji=get_emoji("info"),
            style=discord.ButtonStyle.secondary,
            custom_id="growlink:promote:info",
        )

    async def callback(self, interaction: discord.Interaction):
        await PromoteInformationView.send(interaction)

class PromoteGuideButton(discord.ui.Button):
    def __init__(self):
        super().__init__(
            label="Guide",
            emoji=get_emoji("guide"),
            style=discord.ButtonStyle.secondary,
            custom_id="growlink:promote:guide",
        )

    async def callback(self, interaction: discord.Interaction):
        await PromoteGuideView.send(interaction)