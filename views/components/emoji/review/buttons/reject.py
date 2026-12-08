import discord

from views.components.emoji.review.review_utils import (
    check_reviewer,
    is_pending,
    create_updated_embed,
    disable_review_buttons,
)


class RejectEmojiButton(discord.ui.Button):

    def __init__(self):
        super().__init__(
            label="Reject",
            style=discord.ButtonStyle.danger,
            custom_id="emoji_review:reject",
        )

    async def callback(
        self,
        interaction: discord.Interaction,
    ):
        if not await check_reviewer(interaction):
            return

        await interaction.response.defer(ephemeral=True)

        message = interaction.message

        if not message or not message.embeds:
            await interaction.followup.send(
                "Invalid emoji submission.",
                ephemeral=True,
            )
            return

        if not is_pending(message):
            await interaction.followup.send(
                "This submission has already been reviewed.",
                ephemeral=True,
            )
            return

        embed = create_updated_embed(
            message,
            "Rejected",
            discord.Color.red(),
        )

        embed.add_field(
            name="Reviewed By",
            value=interaction.user.mention,
            inline=False,
        )

        disable_review_buttons(self.view)

        await message.edit(
            embed=embed,
            view=self.view,
        )

        await interaction.followup.send(
            "Emoji submission rejected.",
            ephemeral=True,
        )