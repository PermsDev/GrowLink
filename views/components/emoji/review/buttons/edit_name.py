import discord

from views.components.emoji.review.review_utils import (
    check_reviewer,
    is_pending,
    get_submission_name,
)

from views.components.emoji.review.review_modal import EmojiNameModal


class EditEmojiNameButton(discord.ui.Button):

    def __init__(self):
        super().__init__(
            label="Edit Name",
            style=discord.ButtonStyle.secondary,
            custom_id="emoji_review:edit_name",
        )

    async def callback(
        self,
        interaction: discord.Interaction,
    ):
        if not await check_reviewer(interaction):
            return

        message = interaction.message

        if not message or not message.embeds:
            await interaction.response.send_message(
                "Invalid emoji submission.",
                ephemeral=True,
            )
            return

        if not is_pending(message):
            await interaction.response.send_message(
                "This submission is no longer pending.",
                ephemeral=True,
            )
            return

        await interaction.response.send_modal(
            EmojiNameModal(
                message=message,
                current_name=get_submission_name(message),
            )
        )