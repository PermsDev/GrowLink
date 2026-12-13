import discord

from discord import app_commands
from discord.ext import commands

from views.commands.clash.guide.view import ClashGuideView
from config.paths import RAINBOW_LINE_PATH

from views.commands.clash.information.view import ClashInformationView


class Clash(commands.GroupCog, group_name="clash"):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="guide",
        description="View Clash Guide",
    )
    async def guide(self, interaction: discord.Interaction):
        view = ClashGuideView(
            owner_id=interaction.user.id,
        )

        await interaction.response.send_message(
            embed=view.embed,
            view=view,
            file=discord.File(
                RAINBOW_LINE_PATH,
                filename="GlowingRGBLine.gif",
            ),
            ephemeral=True,
        )

    @app_commands.command(
        name="information",
        description="View Clash Information",
    )
    async def information(self, interaction: discord.Interaction):
        view = ClashInformationView(
            owner_id=interaction.user.id,
        )

        await interaction.response.send_message(
            embed=view.embed,
            view=view,
            file=discord.File(
                RAINBOW_LINE_PATH,
                filename="GlowingRGBLine.gif",
            ),
            ephemeral=True,
        )


async def setup(bot):
    await bot.add_cog(Clash(bot))