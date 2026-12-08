
import io
import discord
from discord import app_commands
from discord.ext import commands

from views.components.emoji.emoji_view import EmojiListView
from views.components.emoji.review import (
    EmojiReviewView,
    is_valid_emoji_name,
)
from config.settings import EMOJI_REVIEW_CHANNEL_ID


class Emoji(commands.Cog):

    emoji = app_commands.Group(
        name="emoji",
        description="Manage GrowLink emojis."
    )

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @emoji.command(
        name="list",
        description="Display the available GrowLink emojis."
    )
    async def emoji_list(
        self,
        interaction: discord.Interaction,
    ):
        await interaction.response.defer(ephemeral=True)

        await interaction.followup.send(
            view=EmojiListView(),
            ephemeral=True,
        )

    @emoji.command(
        name="add",
        description="Submit a new emoji for review."
    )
    @app_commands.describe(
        name="The name of the emoji.",
        image="The image to upload as an emoji."
    )
    async def emoji_add(
        self,
        interaction: discord.Interaction,
        name: str,
        image: discord.Attachment,
    ):
        await interaction.response.defer(ephemeral=True)

        if not is_valid_emoji_name(name):
            await interaction.followup.send(
                "Emoji name must contain 2–32 letters, numbers, or underscores.",
                ephemeral=True,
            )
            return

        if image.size > 256 * 1024:
            await interaction.followup.send(
                "Image size must not exceed 256 KiB.",
                ephemeral=True,
            )
            return

        if image.content_type not in (
            "image/png",
            "image/jpeg",
            "image/gif",
            "image/webp",
            "image/avif",
        ):
            await interaction.followup.send(
                "Only PNG, JPEG, GIF, WEBP, and AVIF images are supported.",
                ephemeral=True,
            )
            return

        review_channel = self.bot.get_channel(
            EMOJI_REVIEW_CHANNEL_ID
        )

        if review_channel is None:
            try:
                review_channel = await self.bot.fetch_channel(
                    EMOJI_REVIEW_CHANNEL_ID
                )
            except discord.HTTPException:
                await interaction.followup.send(
                    "Emoji review channel could not be found.",
                    ephemeral=True,
                )
                return

        try:
            image_bytes = await image.read()

            embed = discord.Embed(
                title="Emoji Submission",
                color=discord.Color.orange(),
            )

            embed.add_field(
                name="Emoji Name",
                value=f"`{name}`",
                inline=True,
            )

            embed.add_field(
                name="Status",
                value="Pending",
                inline=True,
            )

            embed.add_field(
                name="Submitted By",
                value=interaction.user.mention,
                inline=False,
            )

            embed.set_image(
                url=f"attachment://{image.filename}"
            )

            await review_channel.send(
                embed=embed,
                file=discord.File(
                    io.BytesIO(image_bytes),
                    filename=image.filename,
                ),
                view=EmojiReviewView(self.bot),
            )

            await interaction.followup.send(
                "Your emoji submission has been sent for review.",
                ephemeral=True,
            )

        except discord.HTTPException:
            await interaction.followup.send(
                "Failed to submit emoji for review.",
                ephemeral=True,
            )

        except Exception:
            await interaction.followup.send(
                "An unexpected error occurred while submitting the emoji.",
                ephemeral=True,
            )


async def setup(bot: commands.Bot):
    bot.add_view(EmojiReviewView(bot))
    await bot.add_cog(Emoji(bot))
