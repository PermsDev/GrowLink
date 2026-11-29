import discord

from database.growlink.emoji_manager import get_emoji
from views.promote.promote_select import PromoteSelect
from views.promote.promote_buttons import (
    PromoteInformationButton,
    PromoteGuideButton,
    PromoteButton,
)
from views.promote.promotion.review_button import EmojiListButton


class PromoteView(discord.ui.LayoutView):

    def __init__(self):
        super().__init__(timeout=None)

        self.add_item(
            discord.ui.Container(
                discord.ui.TextDisplay(
                    f"## {get_emoji('DigiVend')} GrowLink Promote\n"
                    "Promote your Growtopia items, worlds, or services "
                    "across Discord servers that have GrowLink Promote enabled."
                ),
                accent_colour=discord.Color.green(),
            )
        )

        self.add_item(
            discord.ui.ActionRow(
                PromoteSelect()
            )
        )

        self.add_item(
            discord.ui.ActionRow(
                EmojiListButton(),
                PromoteInformationButton(),
                PromoteGuideButton(),
            )
        )


class PromoteLegacyView(discord.ui.View):

    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(PromoteButton())


class PromoteViews:

    @staticmethod
    def register(bot: discord.Client):
        bot.add_view(PromoteView())
        bot.add_view(PromoteLegacyView())