import discord
from discord.ext import commands

from views.components.emoji.review.buttons import (
    ApproveEmojiButton,
    RejectEmojiButton,
    EditEmojiNameButton,
)


class EmojiReviewView(discord.ui.View):

    def __init__(self, bot: commands.Bot):
        super().__init__(timeout=None)

        self.add_item(ApproveEmojiButton(bot))
        self.add_item(RejectEmojiButton())
        self.add_item(EditEmojiNameButton())