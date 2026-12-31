import discord


class WebhookLimitReached(Exception):
    def __init__(self):
        super().__init__(
            "This channel has reached the maximum webhook limit (15). "
            "Please remove an unused webhook and try again."
        )


class WebhookPermissionError(Exception):
    def __init__(self, message: str):
        super().__init__(message)


class WebhookDeleteError(Exception):
    def __init__(self, message: str):
        super().__init__(message)


class WebhookSendError(Exception):
    def __init__(self, message: str):
        super().__init__(message)
        
class IntroductionPermissionError(Exception):
    def __init__(
        self,
        permissions: dict,
        bot_name: str,
        bot_role: discord.Role,
        channel: discord.TextChannel,
    ):
        self.permissions = permissions
        self.bot_name = bot_name
        self.bot_role = bot_role
        self.channel = channel

        super().__init__("Introduction permissions are incomplete.")
        

class PromotePermissionError(Exception):
    def __init__(
        self,
        permissions: dict,
        bot_role: discord.Role,
        channel: discord.TextChannel,
    ):
        self.permissions = permissions
        self.bot_role = bot_role
        self.channel = channel

        super().__init__("Promote permissions are incomplete.")
