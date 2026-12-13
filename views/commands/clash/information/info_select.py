import discord

from database.growlink.emoji_manager import get_emoji
from views.commands.clash.clash_category import CLASH_CATEGORIES, CLASH_EMOJI
from config.paths import RAINBOW_LINE_PATH

class ClashInformationSelect(discord.ui.Select):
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
            custom_id="growlink:clash:information:select",
        )

    async def callback(self, interaction: discord.Interaction):
        if interaction.user.id != self.owner_id:
            await interaction.response.send_message(
                "This menu is not yours to use.",
                ephemeral=True,
            )
            return

        from views.commands.clash.information.view import ClashInformationView

        new_view = ClashInformationView(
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
