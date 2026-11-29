import discord

from database.growlink.emoji_manager import get_emoji


class PromoteInformationView:
    @staticmethod
    async def send(interaction: discord.Interaction):
        await interaction.response.send_message(
            f"## {get_emoji('info')} About GrowLink Promote\n"
            "GrowLink Promote is a cross-server promotion "
            "system designed for the Growtopia community.\n\n"
            "It allows you to advertise items, worlds, and "
            "services to a wider audience through Discord "
            "servers that have GrowLink Promote enabled.\n\n"
            "**Available Features:**\n"
            f"{get_emoji('checklist')} Cross-server promotion distribution\n"
            f"{get_emoji('checklist')} Buying and Selling promotions\n"
            f"{get_emoji('checklist')} Custom promotion descriptions\n"
            f"{get_emoji('checklist')} Buyer deadline for Buying promotions\n"
            f"{get_emoji('checklist')} Direct messaging through DM User\n\n"
            "**Promotion Distribution:**\n"
            "Once published, your promotion is distributed "
            "to configured promotion channels across eligible "
            "Discord servers.\n\n"
            f"-# {get_emoji('warning')} GrowLink Promote is currently in beta testing. "
            "Features and availability may change.",
            ephemeral=True,
        )