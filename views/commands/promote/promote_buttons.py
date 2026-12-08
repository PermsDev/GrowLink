import logging
import discord

from database.growlink.emoji_manager import get_emoji
from views.commands.promote.info.views import PromoteInformationView
from views.commands.promote.guide.views import PromoteGuideView

logger = logging.getLogger(__name__)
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