
import discord
import time
import logging

from database.growlink.emoji_manager import get_emoji

logger = logging.getLogger(__name__)


class PromoteButton(discord.ui.Button):
    def __init__(self):
        super().__init__(
            label="Promote Item / World",
            emoji=get_emoji("Megaphone"),
            style=discord.ButtonStyle.success,
            custom_id="growlink:promote:start",
        )

    async def callback(self, interaction: discord.Interaction):
        started = time.monotonic()

        try:
            from views.commands.promote.promote_view import PromoteView

            arrow = get_emoji("redArrow")
            warning = get_emoji("warning")

            await interaction.response.send_message(
                f"## {warning} Promotion System Updated\n"
                f"🇬🇧 The button you just clicked has been "
                "replaced with a new promotion system.\n"
                "Please use the selection menu in the following "
                "message to create your promotion.\n\n"
                f"🇮🇩 Tombol yang baru saja Anda klik telah "
                "diganti dengan sistem promosi baru.\n"
                "Silakan gunakan menu pilihan pada pesan berikut "
                "untuk membuat promosi Anda.",
                ephemeral=True,
            )

            await interaction.followup.send(
                view=PromoteView(),
                ephemeral=True,
            )

        except discord.HTTPException:
            logger.exception(
                f"[Promote] Failed after "
                f"{time.monotonic() - started:.3f}s"
            )


class PromoteLegacyView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(PromoteButton())
