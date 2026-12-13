
import math
import discord

from database.growlink.emoji_manager import get_emoji
from views.commands.clash.clash_category import CLASH_EMOJI


def add_clash_information(
    embed: discord.Embed,
    category_key: str,
    category_name: str,
    anomalized_name: str,
    quest_name: str,
    description: str,
    personal_points: int,
    guild_points: int,
    reliable_points: int,
    pristine_points: int,
    elegant_points: int,
):
    reliable_emoji = get_emoji(CLASH_EMOJI[category_key]["reliable"])
    pristine_emoji = get_emoji(CLASH_EMOJI[category_key]["pristine"])
    elegant_emoji = get_emoji(CLASH_EMOJI[category_key]["elegant"])

    potion_emoji = get_emoji("ElegantPotion")
    elegant_bonus = elegant_points * 1.10
    anomalized_url_name = anomalized_name.replace(" ", "_")

    embed.description = (
        f"## {elegant_emoji} {category_name} — Information\n"
        f"{description}\n\n"
        f"Personal Contribution : **{personal_points:,} Points.**\n"
        f"Guild Contribution : **{guild_points:,} Points.**\n\n"
        "The following is required to reach #20 prize using the appropriate tools:\n\n"

        f"{reliable_emoji} **[Anomalized Reliable {anomalized_name}](https://growtopiawiki.com/w/Reliable_Anomalizer#tabber-{anomalized_url_name})** → {reliable_points} Points\n"\
        f"╰ {math.ceil(personal_points / reliable_points):,} {quest_name}.\n\n"\
        f"{pristine_emoji} **[Anomalized Pristine {anomalized_name}](https://growtopiawiki.com/w/Pristine_Anomalizer#tabber-{anomalized_url_name})** → {pristine_points} Points\n"\
        f"╰ {math.ceil(personal_points / pristine_points):,} {quest_name}.\n\n"\
        f"{elegant_emoji} **[Anomalized Elegant {anomalized_name}](https://growtopiawiki.com/w/Elegant_Anomalizer#tabber-{anomalized_url_name})** → {elegant_points} Points\n"\
        f"╰ {math.ceil(personal_points / elegant_points):,} {quest_name}.\n\n"
        
        f"### {potion_emoji} Elegant Potion\n"
        "Food Buff: Anomalizers mod for **30 minutes**. Increases all points gained from Elegant Anomalizers by **10%**.\n\n"
        f"**Crafting Recipe:** <a:AnyElegant:1580789380069462216> 1 [Any Elegant Anomalizer](https://growtopiawiki.com/w/Elegant_Anomalizer) + "
        f"{get_emoji('Toffee')} 1 [Toffee Block](https://growtopiawiki.com/w/Toffee_Block) + "
        f"{get_emoji('StarshipPackingCrate')} 1 [Starship Packing Crate](https://growtopiawiki.com/w/Starship_Packing_Crate).\n\n"
        "Required amount when using:\n"
        f"{elegant_emoji} **Elegant {anomalized_name}** + {potion_emoji} **Potion** → {int(elegant_bonus)} Points\n"
        f"╰ {math.ceil(personal_points / elegant_bonus):,} {quest_name}."
    )
