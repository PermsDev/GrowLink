import discord
from discord.ext import commands

import logging

from database.growlink.emoji_manager import (
    set_emoji,
    reload_emojis,
)

from views.components.emoji.review.review_utils import (
    check_reviewer,
    is_valid_emoji_name,
    is_pending,
    get_submission_name,
    create_updated_embed,
    disable_review_buttons,
)

logger = logging.getLogger(__name__)

class ApproveEmojiButton(discord.ui.Button):

    def __init__(self, bot: commands.Bot):
        super().__init__(
            label="Approve",
            style=discord.ButtonStyle.success,
            custom_id="emoji_review:approve",
        )

        self.bot = bot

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

        name = get_submission_name(message)

        if not is_valid_emoji_name(name):
            await interaction.followup.send(
                "Invalid emoji name.",
                ephemeral=True,
            )
            return

        image_url = None

        if message.attachments:
            image_url = message.attachments[0].url

        elif message.embeds[0].image:
            image_url = message.embeds[0].image.url

        if not image_url:
            await interaction.followup.send(
                "Emoji image attachment was not found.",
                ephemeral=True,
            )
            return

        try:
            async with self.bot.http._HTTPClient__session.get(image_url) as response:
                if response.status != 200:
                    await interaction.followup.send(
                        "Failed to download emoji image.",
                        ephemeral=True,
                    )
                    return

                image_bytes = await response.read()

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

            embed = create_updated_embed(
                message,
                "Approved",
                discord.Color.green(),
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
                f"Emoji successfully approved: {application_emoji}",
                ephemeral=True,
            )

        except discord.HTTPException as error:
            logger.error(
                f"[Emoji Approval] HTTP Error: "
                f"Status={error.status} | "
                f"Code={error.code} | "
                f"Message={error.text}"
            )
            
            await interaction.followup.send(
                "Failed to create application emoji.",
                ephemeral=True,
            )

        except Exception:
            await interaction.followup.send(
                "An unexpected error occurred while approving the emoji.",
                ephemeral=True,
            )