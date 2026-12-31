
import discord
import logging

from discord import app_commands
from discord.ext import commands

from config.constants import (
    INTRO_ROLE_KEY,
    FEATURE_INTRODUCTION,
    FEATURE_PROMOTION,
)

from services.setup.intro_panel import create_intro_panel, get_higher_roles, get_roles_above_bot
from services.setup.promote_panel import create_promote_panel

from database.growlink.emoji_manager import get_emoji
from database.growlink.role_manager import upsert_role
from database.growlink.feature_manager import set_feature_active

from utils.error_handler import get_error_message
from utils.exceptions import WebhookLimitReached, WebhookPermissionError, IntroductionPermissionError, PromotePermissionError
from views.commands.introduction.role_hierarchy_view import RoleHierarchyView


logger = logging.getLogger(__name__)


class SetupGroup(app_commands.Group):
    def __init__(self):
        super().__init__(
            name="setup",
            description="Configure GrowLink features.",
            default_permissions=discord.Permissions(administrator=True),
        )

    async def interaction_check(
        self,
        interaction: discord.Interaction,
    ) -> bool:
        if interaction.guild is None:
            await interaction.response.send_message(
                "❌ This command can only be used in a server.",
                ephemeral=True,
            )
            return False

        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message(
                "❌ Only administrators can use this command.",
                ephemeral=True,
            )
            return False

        return True


class Setup(commands.Cog):
    setup_group = SetupGroup()

    def __init__(self, bot: commands.Bot):
        self.bot = bot

    async def acknowledge_interaction(
        self,
        interaction: discord.Interaction,
        command_name: str,
    ) -> bool:
        try:
            await interaction.response.send_message(
                f"⏳ Panel {command_name} sedang dibuat...",
                ephemeral=True,
            )
            return True

        except (discord.NotFound, discord.HTTPException):
            return False

    async def send_result(
        self,
        interaction: discord.Interaction,
        message: str,
        command_name: str,
        view: discord.ui.View | None = None,
    ) -> None:
        try:
            await interaction.edit_original_response(
                content=message,
                embed=None,
                view=view,
                allowed_mentions=discord.AllowedMentions.none(),
            )

        except discord.HTTPException:
            logger.warning(
                "[Setup %s] Failed to update interaction response.",
                command_name,
                exc_info=True,
            )

    
    @setup_group.command(
        name="intro",
        description="Create the Introduction panel.",
    )
    @app_commands.describe(
        channel="Channel where the Introduction panel will be posted.",
        role="Role assigned after completing the Introduction.",
    )
    async def intro(
        self,
        interaction: discord.Interaction,
        channel: discord.TextChannel,
        role: discord.Role | None = None,
    ):
        acknowledged = await self.acknowledge_interaction(
            interaction,
            "Intro",
        )

        if not acknowledged:
            return

        try:
            guild = interaction.guild

            if not guild.chunked:
                await guild.chunk(cache=True)

            await create_intro_panel(
                guild=guild,
                channel=channel,
            )

            await set_feature_active(
                guild_id=guild.id,
                feature_type=FEATURE_INTRODUCTION,
                active=True,
            )

            if role is not None:
                await upsert_role(
                    guild_id=guild.id,
                    role_key=INTRO_ROLE_KEY,
                    role_id=role.id,
                )

            higher_role_count, higher_member_count = get_roles_above_bot(
                guild
            )

            result = (
                f"{get_emoji('check')} Introduction panel created in {channel.mention}."
            )

            view = None

            if higher_role_count > 0:
                bot_role = guild.me.top_role
                higher_roles = get_higher_roles(guild)

                result += (
                    "\n\n"
                    f"{get_emoji('warning')} **Role Hierarchy Warning**\n"
                    "-# Ignore this warning if you intentionally want GrowLink to skip these members.\n"
                    f"• Roles above GrowLink: **{higher_role_count}**\n"
                    f"• Members affected: **{higher_member_count}**\n\n"
                    "GrowLink cannot update the nicknames of these members because their highest role is above its role.\n"
                    f"To fix this, move {bot_role.mention} above their highest roles in **Server Settings → Roles**."
                )

                view = RoleHierarchyView(
                    roles=higher_roles,
                    original_content=result,
                    user_id=interaction.user.id,
                )

            await self.send_result(
                interaction,
                result,
                "Intro",
                view=view,
            )

        except IntroductionPermissionError as error:
            await self.send_result(
                interaction,
                get_error_message(error),
                "Intro",
            )

        except Exception as error:
            logger.exception("[Setup Intro] Failed.")

            await self.send_result(
                interaction,
                get_error_message(error),
                "Intro",
            )


    @setup_group.command(
        name="promote",
        description="Create the Promote panel.",
    )
    @app_commands.describe(
        channel="Channel where the Promote panel will be posted.",
    )
    async def promote(
        self,
        interaction: discord.Interaction,
        channel: discord.TextChannel,
    ):
        acknowledged = await self.acknowledge_interaction(
            interaction,
            "Promote",
        )

        if not acknowledged:
            return

        try:
            await create_promote_panel(
                bot=interaction.client,
                guild=interaction.guild,
                channel=channel,
            )

            await set_feature_active(
                guild_id=interaction.guild.id,
                feature_type=FEATURE_PROMOTION,
                active=True,
            )

            await self.send_result(
                interaction,
                f"✅ Promote panel created in {channel.mention}.",
                "Promote",
            )

        except (WebhookLimitReached, WebhookPermissionError) as error:
            await self.send_result(interaction, get_error_message(error), "Promote")
            
        except PromotePermissionError as error:
            await self.send_result(
                interaction,
                get_error_message(error),
                "Promote",
            )

        except Exception as error:
            logger.exception(
                "[Setup Promote] Failed."
            )

            await self.send_result(
                interaction,
                get_error_message(error),
                "Promote",
            )


async def setup(bot: commands.Bot):
    await bot.add_cog(Setup(bot))

    if bot.tree.get_command("setup") is None:
        bot.tree.add_command(Setup.setup_group)
