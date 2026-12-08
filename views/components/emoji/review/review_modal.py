import discord

from views.components.emoji.review.review_utils import (
    is_valid_emoji_name,
    is_pending,
    create_updated_embed,
    update_embed_field,
)


class EmojiNameModal(discord.ui.Modal):

    def __init__(
        self,
        message: discord.Message,
        current_name: str,
    ):
        super().__init__(
            title="Edit Emoji Name"
        )

        self.message = message

        self.name_input = discord.ui.TextInput(
            label="Emoji Name",
            placeholder="Enter the new emoji name",
            default=current_name,
            min_length=2,
            max_length=32,
            required=True,
        )

        self.add_item(self.name_input)

    async def on_submit(
        self,
        interaction: discord.Interaction,
    ):
        if (
            not interaction.guild
            or not interaction.user.guild_permissions.manage_guild
        ):
            await interaction.response.send_message(
                "You don't have permission to review emojis.",
                ephemeral=True,
            )
            return

        name = self.name_input.value.strip()

        if not is_valid_emoji_name(name):
            await interaction.response.send_message(
                "Emoji name can only contain letters, numbers, and underscores.",
                ephemeral=True,
            )
            return

        if not is_pending(self.message):
            await interaction.response.send_message(
                "This emoji submission is no longer pending.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(ephemeral=True)

        embed = create_updated_embed(
            self.message,
            "Pending",
            discord.Color.orange(),
        )

        update_embed_field(
            embed,
            "Emoji Name",
            f"`{name}`",
        )

        try:
            await self.message.edit(
                embed=embed
            )

            await interaction.followup.send(
                f"Emoji name updated to `{name}`.",
                ephemeral=True,
            )

        except discord.HTTPException:
            await interaction.followup.send(
                "Failed to update emoji name.",
                ephemeral=True,
            )