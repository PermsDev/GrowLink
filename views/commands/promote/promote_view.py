import discord

from database.growlink.emoji_manager import get_emoji
from views.commands.promote.promote_select import PromoteSelect
from views.commands.promote.promote_buttons import (
    PromoteInformationButton,
    PromoteGuideButton,
)
from views.commands.promote.promotion.review_button import EmojiListButton

from views.commands.promote.old.promote_button import PromoteLegacyView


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
                PromoteInformationButton(),
                EmojiListButton(),
                PromoteGuideButton(),
            )
        )

class PromoteViews:

    @staticmethod
    def register(bot: discord.Client):
        bot.add_view(PromoteView())
        bot.add_view(PromoteLegacyView())