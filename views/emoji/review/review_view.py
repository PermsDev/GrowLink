import re
import discord
from discord.ext import commands

from database.growlink.emoji_manager import (
    set_emoji,
    reload_emojis,
)





def is_valid_emoji_name(name: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9_]{2,32}", name))


def get_embed_field(embed: discord.Embed, name: str):
    return next(
        (field for field in embed.fields if field.name == name),
        None
    )


def update_embed_field(
    embed: discord.Embed,
    name: str,
    value: str,
):
    field = get_embed_field(embed, name)

    if field:
        embed.set_field_at(
            embed.fields.index(field),
            name=name,
            value=value,
            inline=field.inline,
        )
    else:
        embed.add_field(
            name=name,
            value=value,
            inline=False,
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
        if not interaction.guild or not interaction.user.guild_permissions.manage_guild:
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

        embed = discord.Embed.from_dict(
            self.message.embeds[0].to_dict()
        )

        status = get_embed_field(embed, "Status")

        if not status or status.value != "Pending":
            await interaction.response.send_message(
                "This emoji submission is no longer pending.",
                ephemeral=True,
            )
            return

        update_embed_field(
            embed,
            "Emoji Name",
            f"`{name}`",
        )

        await self.message.edit(embed=embed)

        await interaction.response.send_message(
            f"Emoji name updated to `{name}`.",
            ephemeral=True,
        )


class EmojiReviewView(discord.ui.View):

    def __init__(self, bot: commands.Bot):
        super().__init__(timeout=None)
        self.bot = bot

    async def check_reviewer(
        self,
        interaction: discord.Interaction,
    ) -> bool:

        if (
            not interaction.guild
            or not interaction.user.guild_permissions.manage_guild
        ):
            await interaction.response.send_message(
                "You don't have permission to review emojis.",
                ephemeral=True,
            )
            return False

        return True

    def get_submission_name(
        self,
        message: discord.Message,
    ) -> str:

        embed = message.embeds[0]
        field = get_embed_field(embed, "Emoji Name")

        return field.value.strip("`") if field else ""

    def is_pending(
        self,
        message: discord.Message,
    ) -> bool:

        field = get_embed_field(
            message.embeds[0],
            "Status",
        )

        return bool(field and field.value == "Pending")

    def create_updated_embed(
        self,
        message: discord.Message,
        status: str,
        color: discord.Color,
    ) -> discord.Embed:

        embed = discord.Embed.from_dict(
            message.embeds[0].to_dict()
        )

        update_embed_field(
            embed,
            "Status",
            status,
        )

        embed.color = color

        return embed

    @discord.ui.button(
        label="Approve",
        style=discord.ButtonStyle.success,
        custom_id="emoji_review:approve",
    )
    async def approve(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ):

        if not await self.check_reviewer(interaction):
            return

        await interaction.response.defer(ephemeral=True)

        message = interaction.message

        if not message or not message.embeds:
            await interaction.followup.send(
                "Invalid emoji submission.",
                ephemeral=True,
            )
            return

        if not self.is_pending(message):
            await interaction.followup.send(
                "This submission has already been reviewed.",
                ephemeral=True,
            )
            return

        name = self.get_submission_name(message)

        if not is_valid_emoji_name(name):
            await interaction.followup.send(
                "Invalid emoji name.",
                ephemeral=True,
            )
            return

        if not message.attachments:
            await interaction.followup.send(
                "Emoji image attachment was not found.",
                ephemeral=True,
            )
            return

        try:
            image_bytes = await message.attachments[0].read()

            application_emoji = await self.bot.create_application_emoji(
                name=name,
                image=image_bytes,
            )

            await set_emoji(
                emoji_key=application_emoji.name,
                emoji_id=application_emoji.id,
                animated=application_emoji.animated,
            )

            await reload_emojis()

            embed = self.create_updated_embed(
                message,
                "Approved",
                discord.Color.green(),
            )

            embed.add_field(
                name="Reviewed By",
                value=interaction.user.mention,
                inline=False,
            )

            for item in self.children:
                item.disabled = True

            await message.edit(
                embed=embed,
                view=self,
            )

            await interaction.followup.send(
                f"Emoji successfully approved: {application_emoji}",
                ephemeral=True,
            )

        except discord.HTTPException as error:
            await interaction.followup.send(
                f"Failed to create application emoji: {error}",
                ephemeral=True,
            )

        except Exception:
            await interaction.followup.send(
                "An unexpected error occurred while approving the emoji.",
                ephemeral=True,
            )

    @discord.ui.button(
        label="Reject",
        style=discord.ButtonStyle.danger,
        custom_id="emoji_review:reject",
    )
    async def reject(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ):

        if not await self.check_reviewer(interaction):
            return

        message = interaction.message

        if not message or not message.embeds:
            await interaction.response.send_message(
                "Invalid emoji submission.",
                ephemeral=True,
            )
            return

        if not self.is_pending(message):
            await interaction.response.send_message(
                "This submission has already been reviewed.",
                ephemeral=True,
            )
            return

        embed = self.create_updated_embed(
            message,
            "Rejected",
            discord.Color.red(),
        )

        embed.add_field(
            name="Reviewed By",
            value=interaction.user.mention,
            inline=False,
        )

        for item in self.children:
            item.disabled = True

        await message.edit(
            embed=embed,
            view=self,
        )

        await interaction.response.send_message(
            "Emoji submission rejected.",
            ephemeral=True,
        )

    @discord.ui.button(
        label="Edit Name",
        style=discord.ButtonStyle.secondary,
        custom_id="emoji_review:edit_name",
    )
    async def edit_name(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ):

        if not await self.check_reviewer(interaction):
            return

        message = interaction.message

        if not message or not message.embeds:
            await interaction.response.send_message(
                "Invalid emoji submission.",
                ephemeral=True,
            )
            return

        if not self.is_pending(message):
            await interaction.response.send_message(
                "This submission has already been reviewed.",
                ephemeral=True,
            )
            return

        await interaction.response.send_modal(
            EmojiNameModal(
                message=message,
                current_name=self.get_submission_name(message),
            )
        )
