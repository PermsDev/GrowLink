
import discord

from datetime import datetime

from views.commands.promote.utils import (
    PROMOTE_TITLES,
    get_promotion_emoji,
)


class PromoteDMUserModal(discord.ui.Modal):

    def __init__(
        self,
        submitter: discord.abc.User,
        promote_type: str,
        promotion_date: datetime,
    ):
        super().__init__(title="Contact Promotion Owner")

        self.submitter = submitter
        self.promote_type = promote_type
        self.promotion_date = promotion_date

        self.message = discord.ui.TextInput(
            label="Your Message",
            placeholder="Write your message to the promotion owner...",
            style=discord.TextStyle.paragraph,
            min_length=1,
            max_length=2000,
            required=True,
        )

        self.add_item(self.message)

    async def on_submit(self, interaction: discord.Interaction):

        sender_name = getattr(
            interaction.user,
            "display_name",
            interaction.user.name,
        )

        promotion_title = PROMOTE_TITLES.get(
            self.promote_type,
            self.promote_type.title(),
        )

        promotion_emoji = get_promotion_emoji(
            self.promote_type
        )

        promotion_date = discord.utils.format_dt(
            self.promotion_date,
            style="F",
        )

        dm_view = discord.ui.LayoutView(timeout=None)

        dm_view.add_item(
            discord.ui.Container(
                discord.ui.TextDisplay(
                    f"**Promotion Type:** {promotion_emoji} {promotion_title}\n"
                    f"**Promotion Date:** {promotion_date}\n"
                    f"**Sent By:** {sender_name}"
                ),
                discord.ui.Separator(visible=True),
                discord.ui.TextDisplay(
                    f"**Message**\n{self.message.value}"
                ),
                accent_colour=discord.Color.green(),
            )
        )

        try:
            await self.submitter.send(
                "Hello! Someone is interested in your promotion."
            )

            await self.submitter.send(
                view=dm_view
            )

            await interaction.response.send_message(
                "Your message has been sent to the promotion owner.",
                ephemeral=True,
            )

        except discord.Forbidden:
            await interaction.response.send_message(
                "Unable to send a DM. The promotion owner may have disabled direct messages.",
                ephemeral=True,
            )

        except discord.HTTPException as error:
            print(
                f"[Promotion DM] Failed to send DM: "
                f"{error.status} | {error.code} | {error.text}"
            )

            await interaction.response.send_message(
                "Failed to send your message. Please try again later.",
                ephemeral=True,
            )
