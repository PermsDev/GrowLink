
import discord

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
        from views.commands.clash.guide.view import ClashGuideView

        is_api_view = (
            getattr(self.view, "managed_by_api", False)
            and getattr(self.view, "timer_message_id", None) is None
        )

        if not is_api_view and interaction.user.id != self.owner_id:
            await interaction.response.send_message(
                "This menu is not yours to use.",
                ephemeral=True,
            )
            return

        timer_message_id = (
            self.view.message.id
            if is_api_view and self.view.message
            else getattr(self.view, "timer_message_id", None)
        )

        new_view = ClashGuideView(
            owner_id=interaction.user.id if is_api_view else self.owner_id,
            selected=self.values[0],
            managed_by_api=getattr(self.view, "managed_by_api", False),
            timer_message_id=timer_message_id,
        )

        file = discord.File(
            RAINBOW_LINE_PATH,
            filename="GlowingRGBLine.gif",
        )

        if is_api_view:
            await interaction.response.send_message(
                embed=new_view.embed,
                view=new_view,
                file=file,
                ephemeral=True,
            )
            return

        await interaction.response.edit_message(
            embed=new_view.embed,
            view=new_view,
            attachments=[file],
        )
