
from datetime import datetime

import discord

from database.growlink.emoji_manager import get_emoji
from utils.moderation.delete_scheduler import reset_delete_timer

from views.commands.clash.guide.guide_select import CLASH_GUIDE
from views.commands.clash.clash_category import CLASH_CATEGORIES, CLASH_EMOJI


class ClashGuideView(discord.ui.View):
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
            title="GUILD CLASH — GUIDE",
            color=discord.Color(0xB8A1EC),
        )

        if selected is None:
            self.add_main_guide(embed)
        else:
            self.add_category_guide(embed, selected)

        embed.set_image(
            url="attachment://GlowingRGBLine.gif"
        )

        embed.set_footer(
            text=f"© Copyright GrowLink {datetime.now().year}"
        )

        self.embed = embed

        # Select dinonaktifkan sementara karena fitur belum tersedia.
        # self.add_item(
        #     ClashGuideSelect(
        #         owner_id=owner_id,
        #         selected=selected,
        #     )
        # )

    @staticmethod
    def add_main_guide(embed: discord.Embed):
        embed.add_field(
            name=f"{get_emoji('IQ')} Tips and guide",
            value=(
                "**Prepare early: **"
                "Start gathering materials as soon as the calendar is released. "
                "Do not wait until Clash begins.\n"
                "**Stock up on supplies: **"
                "Having extra supplies is better than running out in the middle of the event."
            ),
            inline=False,
        )

        embed.add_field(
            name=f"{get_emoji('GuildNameChanger')} Equipment Preparation",
            value=(
                "Use Anomalizing during the Clash period to earn Contribution Points.\n\n"
                "**Pristine Tools:** "
                f"{' '.join(get_emoji(emojis['pristine']) for emojis in CLASH_EMOJI.values())}\n\n"
                "**Optional:**\n"
                f"**{get_emoji('ElegantPotion')} Elegant Potion** or **{get_emoji('PristinePotion')} Pristine Potion**\n"
                "-# Use Potions to increase Contribution Points by 10% for 30 minutes.\n\n"
                f"**{get_emoji('Trawlerman')} Trawlerman's Friend**\n"
                "-# Reduces bait bite time by up to 50% for 30 minutes.\n\n"
                f"**{get_emoji('SkillSpice')} Skill Spice**\n"
                "-# Reduces the chance of Skill Failure in Surgery and Startopia Missions by up to 50% for 30 minutes."
            ),
            inline=False,
        )

    @staticmethod
    def add_category_guide(
        embed: discord.Embed,
        selected: str,
    ):
        category = CLASH_CATEGORIES.get(selected)
        guide = CLASH_GUIDE.get(selected)

        if category is None or guide is None:
            embed.description = "Guide not available."
            return

        embed.description = (
            f"### {category}\n"
            f"{guide}"
        )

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
