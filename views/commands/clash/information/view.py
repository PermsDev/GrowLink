
from datetime import datetime

import discord

from database.growlink.emoji_manager import get_emoji
from utils.moderation.delete_scheduler import reset_delete_timer

from views.commands.clash.information.info_select import ClashInformationSelect
from views.commands.clash.information.categories import CLASH_INFORMATION
from views.commands.clash.clash_category import CLASH_EMOJI


class ClashInformationView(discord.ui.View):
    def __init__(
        self,
        owner_id: int,
        selected: str | None = None,
        managed_by_api: bool = False,
        timer_message_id: int | None = None,
    ):
        super().__init__(timeout=3600)

        self.owner_id = owner_id
        self.selected = selected
        self.managed_by_api = managed_by_api
        self.timer_message_id = timer_message_id
        self.message = None

        embed = discord.Embed(
            title="SEASONAL CLASH — INFORMATION",
            color=discord.Color(0xB8A1EC),
        )

        if selected is None:
            self.add_main_information(embed)
        else:
            self.add_category_information(embed, selected)

        embed.set_image(
            url="attachment://GlowingRGBLine.gif"
        )

        embed.set_footer(
            text=f"© Copyright GrowLink {datetime.now().year}"
        )

        self.embed = embed

        self.add_item(
            ClashInformationSelect(
                owner_id=owner_id,
                selected=selected,
            )
        )

    @staticmethod
    def add_main_information(embed: discord.Embed):
        embed.description = (
            "Seasonal Clash is a competitive event in Growtopia "
            "where players collect **Clash Points** to compete "
            "on individual and Guild leaderboards."
        )

        embed.add_field(
            name="Clash Series & Seasons",
            value=(
                "A **Clash Series** lasts for one year, starting "
                "in July and ending in June of the following year.\n\n"
                "Each Series consists of three Seasons:\n"
                "<:SummerToken:1580760004011491562> [**Summer Season:**](https://growtopiawiki.com/w/Summer_Clash/2018) July – October\n"
                "<:WinterToken:1580760042657816699> [**Winter Season:**](https://growtopiawiki.com/w/Winter_Clash/2018) November – February\n"
                "<:SpringToken:1580759965650653335> [**Spring Season:**](https://growtopiawiki.com/w/Spring_Clash/2019) March – June\n\n"
                "Each Season lasts four months and features "
                "its own series of Grow Events."
            ),
            inline=False,
        )

        embed.add_field(
            name="Grow Events",
            value=(
                "There are [**8 Grow Event categories**](https://growtopiawiki.com/w/Seasonal_Clash#Grow_Events):\n\n"
                f"{get_emoji(CLASH_EMOJI['block_builders']['elegant'])} **Block Builders** — Placing Blocks.\n"
                f"{get_emoji(CLASH_EMOJI['block_bashers']['elegant'])} **Block Bashers** — Punching Blocks.\n"
                f"{get_emoji(CLASH_EMOJI['harvest_heroes']['elegant'])} **Harvest Heroes** — Harvesting.\n"
                f"{get_emoji(CLASH_EMOJI['speedy_splicers']['elegant'])} **Speedy Splicers** — Seed Splicing.\n"
                f"{get_emoji(CLASH_EMOJI['fishing_fanatics']['elegant'])} **Fishing Fanatics** — Fishing.\n"
                f"{get_emoji(CLASH_EMOJI['cooking_conquerors']['elegant'])} **Cooking Conquerors** — Cooking.\n"
                f"{get_emoji(CLASH_EMOJI['surgery_stars']['elegant'])} **Surgery Stars** — Successful Surgeries.\n"
                f"{get_emoji(CLASH_EMOJI['super_startopians']['elegant'])} **Super Startopians** — Completing Voyages."
            ),
            inline=False,
        )

        embed.add_field(
            name="Event Duration",
            value=(
                "Each Grow Event lasts **3 days**, starting "
                "Friday at 00:00 and ending Monday at 00:00 "
                "(Growtopia Time)."
            ),
            inline=False,
        )

    @staticmethod
    def add_category_information(
        embed: discord.Embed,
        selected: str,
    ):
        information = CLASH_INFORMATION.get(selected)

        if information is None:
            embed.title = None
            embed.description = "Information not available."
            return

        embed.title = None
        information(embed)

    async def interaction_check(
        self,
        interaction: discord.Interaction,
    ) -> bool:
        is_public_api_view = (
            self.managed_by_api
            and self.timer_message_id is None
        )

        if not is_public_api_view and interaction.user.id != self.owner_id:
            await interaction.response.send_message(
                "This menu is not yours to use.",
                ephemeral=True,
            )
            return False

        if self.managed_by_api:
            message_id = (
                self.timer_message_id
                or (self.message.id if self.message else None)
            )

            if message_id:
                await reset_delete_timer(
                    message_id=message_id,
                    delete_after=300,
                    queue_key="clash_view",
                )

        return True

    async def on_timeout(self):
        for item in self.children:
            item.disabled = True

        if self.message:
            try:
                await self.message.edit(view=self)
            except discord.HTTPException:
                pass
