
import discord
import json

from pathlib import Path

from database.growlink.emoji_manager import get_emoji
from views.components.language_select import LanguageSelect


class PromoteGuideView:

    @staticmethod
    def load_translations():
        file_path = (
            Path(__file__).resolve().parents[3]
            / "locales"
            / "promote"
            / "guide.json"
        )

        with file_path.open("r", encoding="utf-8") as file:
            return json.load(file)["translations"]

    @staticmethod
    def create_content(translations: dict, language: str):
        data = translations.get(language, translations["en"])

        content = [
            f"## {data['title'].format(guide=get_emoji('guide'))}",
            data["description"],
        ]

        for step in data["steps"]:
            content.append(f"### {step['title']}")
            content.append(step["description"])

            for option in step.get("options", []):
                content.append(
                    f"- {get_emoji('checklist')} {option}"
                )

        content.append(
            f"\n-# {data['warning'].format(warning=get_emoji('warning'))}"
        )

        return "\n".join(content)

    @staticmethod
    def create_view(translations: dict, current_language: str):
        view = discord.ui.View(timeout=300)

        async def language_callback(interaction, selected_language):
            await interaction.response.edit_message(
                content=PromoteGuideView.create_content(
                    translations,
                    selected_language,
                ),
                view=PromoteGuideView.create_view(
                    translations,
                    selected_language,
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
        translations = PromoteGuideView.load_translations()

        if current_language not in translations:
            current_language = "en"

        await interaction.response.send_message(
            content=PromoteGuideView.create_content(
                translations,
                current_language,
            ),
            view=PromoteGuideView.create_view(
                translations,
                current_language,
            ),
            ephemeral=True,
        )
