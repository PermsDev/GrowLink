import discord
import json

from pathlib import Path

from database.growlink.emoji_manager import get_emoji
from database.growlink.feature_manager import get_active_feature_guild_ids
from views.components.language_select import LanguageSelect


class PromoteInformationView:

    @staticmethod
    def load_translations():
        file_path = (
            Path(__file__).resolve().parents[3]
            / "locales"
            / "promote"
            / "info.json"
        )

        with file_path.open("r", encoding="utf-8") as file:
            return json.load(file)["translations"]

    @staticmethod
    def create_content(
        translations: dict,
        language: str,
        target_guild_count: int,
    ):
        data = translations.get(
            language,
            translations["en"],
        )

        features = "\n".join(
            f"{get_emoji('checklist')} {feature}"
            for feature in data["features"]
        )

        return (
            f"## {data['title'].format(info=get_emoji('info'))}\n"
            f"{data['description']}\n\n"
            f"**{data['features_title']}:**\n"
            f"{features}\n\n"
            f"**{data['distribution_title']}:**\n"
            f"{data['distribution']}\n\n"
            f"{get_emoji('discord')} **{target_guild_count} Servers**\n\n"
            f"-# {data['warning'].format(warning=get_emoji('warning'))}"
        )

    @staticmethod
    def create_view(
        translations: dict,
        current_language: str,
        target_guild_count: int,
    ):
        view = discord.ui.View(timeout=300)

        async def language_callback(
            interaction: discord.Interaction,
            selected_language: str,
        ):
            await interaction.response.edit_message(
                content=PromoteInformationView.create_content(
                    translations,
                    selected_language,
                    target_guild_count,
                ),
                view=PromoteInformationView.create_view(
                    translations,
                    selected_language,
                    target_guild_count,
                ),
            )

        view.add_item(
            LanguageSelect(
                translations=translations,
                current_language=current_language,
                callback_handler=language_callback,
            )
        )

        return view

    @staticmethod
    async def send(
        interaction: discord.Interaction,
        current_language: str = "en",
    ):
        translations = PromoteInformationView.load_translations()

        if current_language not in translations:
            current_language = "en"

        target_guild_count = len(
            await get_active_feature_guild_ids("promotion")
        )

        await interaction.response.send_message(
            content=PromoteInformationView.create_content(
                translations,
                current_language,
                target_guild_count,
            ),
            view=PromoteInformationView.create_view(
                translations,
                current_language,
                target_guild_count,
            ),
            ephemeral=True,
        )