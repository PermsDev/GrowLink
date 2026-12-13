
import discord

from pathlib import Path

from database.growlink.emoji_manager import get_emoji
from views.commands.clash.clash_category import CLASH_CATEGORIES, CLASH_EMOJI
from config.paths import RAINBOW_LINE_PATH

CLASH_GUIDE = {
    "block_builders": "Detailed GUIDE for Block Builder will be added soon.",
    "block_bashers": "Detailed GUIDE for Block Basher will be added soon.",
    "harvest_heroes": "Detailed GUIDE for Harvest Heroes will be added soon.",
    "speedy_splicers": "Detailed GUIDE for Speedy Splicers will be added soon.",
    "fishing_fanatics": "Detailed GUIDE for Fishing Fanatic will be added soon.",
    "cooking_conquerors": "Detailed GUIDE for Cooking Conqueror will be added soon.",
    "surgery_stars": "Detailed GUIDE for Surgery Stars will be added soon.",
    "super_startopians": "Detailed GUIDE for Super Startopian will be added soon.",
}


class ClashGuideSelect(discord.ui.Select):
    def __init__(
        self,
        owner_id: int,
        selected: str | None = None,
    ):
        self.owner_id = owner_id

        options = [
            discord.SelectOption(
                label=label,
                value=value,
                emoji=get_emoji(CLASH_EMOJI[value]["elegant"]),
                default=value == selected,
            )
            for value, label in CLASH_CATEGORIES.items()
        ]

        super().__init__(
            placeholder="Select a Clash category...",
            min_values=1,
            max_values=1,
            options=options,
            custom_id="growlink:clash:guide:select",
        )

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(
                "This menu is not yours to use.",
                ephemeral=True,
            )
            return

        from views.commands.clash.guide.view import ClashGuideView

        new_view = ClashGuideView(
            owner_id=self.owner_id,
            selected=self.values[0],
        )

        await interaction.response.edit_message(
            embed=new_view.embed,
            view=new_view,
            attachments=[
                discord.File(
                    RAINBOW_LINE_PATH,
                    filename="GlowingRGBLine.gif",
                )
            ],
        )