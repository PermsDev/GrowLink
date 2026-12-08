
import discord
from views.commands.promote.utils import DURATION_LABELS

class PromotionDurationSelect(discord.ui.Select):

    def __init__(self, review_view):
        self.review_view = review_view

        options = [
            discord.SelectOption(
                label=label,
                value=value,
            )
            for value, label in DURATION_LABELS.items()
        ]

        super().__init__(
            placeholder="Select promotion duration...",
            min_values=1,
            max_values=1,
            options=options,
            custom_id="promotion:duration",
        )

    async def callback(self, interaction: discord.Interaction):
        self.review_view.selected_duration = self.values[0]

        self.review_view.build_view()

        await interaction.response.edit_message(
            view=self.review_view
        )
