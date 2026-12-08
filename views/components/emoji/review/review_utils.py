import re
import discord


def is_valid_emoji_name(name: str) -> bool:
    return bool(re.fullmatch(r"[A-Za-z0-9_]{2,32}", name))


def get_embed_field(embed: discord.Embed, name: str):
    return next(
        (field for field in embed.fields if field.name == name),
        None
    )


def update_embed_field(
    embed: discord.Embed,
    name: str,
    value: str,
):
    field = get_embed_field(embed, name)

    if field:
        embed.set_field_at(
            embed.fields.index(field),
            name=name,
            value=value,
            inline=field.inline,
        )
    else:
        embed.add_field(
            name=name,
            value=value,
            inline=False,
        )


def get_submission_name(message: discord.Message) -> str:
    if not message.embeds:
        return ""

    field = get_embed_field(
        message.embeds[0],
        "Emoji Name",
    )

    return field.value.strip("`") if field else ""


def is_pending(message: discord.Message) -> bool:
    if not message.embeds:
        return False

    field = get_embed_field(
        message.embeds[0],
        "Status",
    )

    return bool(field and field.value == "Pending")


def create_updated_embed(
    message: discord.Message,
    status: str,
    color: discord.Color,
) -> discord.Embed:

    embed = discord.Embed.from_dict(
        message.embeds[0].to_dict()
    )

    update_embed_field(
        embed,
        "Status",
        status,
    )

    embed.color = color

    return embed


def disable_review_buttons(view: discord.ui.View):
    for item in view.children:
        if isinstance(item, discord.ui.Button):
            item.disabled = True


async def check_reviewer(
    interaction: discord.Interaction,
) -> bool:

    if (
        not interaction.guild
        or not interaction.user.guild_permissions.manage_guild
    ):
        await interaction.response.send_message(
            "You don't have permission to review emojis.",
            ephemeral=True,
        )
        return False

    return True