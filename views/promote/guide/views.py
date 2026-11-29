import discord

from database.growlink.emoji_manager import get_emoji


class PromoteGuideView:
    @staticmethod
    async def send(interaction: discord.Interaction):
        await interaction.response.send_message(
            f"## {get_emoji('guide')} GrowLink Promote Guide\n"
            "Follow these steps to publish your promotion "
            "across the GrowLink network.\n\n"
            "**1. Start a Promotion**\n"
            "Click **Promote Item / World** to begin creating "
            "a new promotion.\n\n"
            "**2. Select Promotion Type**\n"
            "Choose the type of promotion you want to publish:\n"
            f"- {get_emoji('checklist')} **Selling:** Advertise items, worlds, "
            "or services you offer.\n"
            f"- {get_emoji('checklist')} **Buying:** Find items, worlds, "
            "or services you are looking to purchase.\n\n"
            "**3. Enter Promotion Details**\n"
            "Provide the requested information, including your "
            "World Name and promotion description.\n\n"
            "**4. Set Buyer Deadline**\n"
            "For Buying promotions, select the desired duration "
            "to specify how long your buying request remains relevant.\n\n"
            "**5. Review Your Promotion**\n"
            "Check your promotion details before publishing. "
            "You can edit your information if something needs "
            "to be corrected.\n\n"
            "**6. Publish Your Promotion**\n"
            "Submit your promotion to distribute it across "
            "eligible servers that have GrowLink Promote enabled.\n\n"
            "**7. Contact the Promoter**\n"
            "Use the **DM User** button on a published promotion "
            "to contact its owner directly.\n\n"
            f"-# {get_emoji('warning')} Make sure your promotion information is accurate "
            "before publishing. Descriptions must contain at least "
            "two words.",
            ephemeral=True,
        )