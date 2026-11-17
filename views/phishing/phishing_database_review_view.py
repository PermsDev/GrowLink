
import re
import discord

from database.growlink.phishing.phishing_image_manager import (
    add_phishing_image,
    get_by_sha256,
)

from services.phishing.image_detector import (
    calculate_sha256,
    calculate_phash,
)


class PhishingDatabaseReviewView(discord.ui.View):

    def __init__(self):
        super().__init__(timeout=None)

    def get_metadata(
        self,
        message: discord.Message,
    ):

        if not message.embeds:
            return None

        metadata = {}

        for field in message.embeds[0].fields:

            if field.name in ("Guild ID", "User ID"):
                match = re.search(
                    r"\d+",
                    field.value,
                )

                if match:
                    metadata[field.name] = int(
                        match.group()
                    )

        if "User ID" not in metadata:
            return None

        return metadata

    @discord.ui.button(
        label="Approve",
        style=discord.ButtonStyle.success,
        custom_id="phishing_database_review:approve",
    )
    async def approve(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ):

        message = interaction.message

        if message is None:
            await interaction.response.send_message(
                "Review message tidak ditemukan.",
                ephemeral=True,
            )
            return

        if not message.attachments:
            await interaction.response.send_message(
                "Tidak ada gambar untuk diproses.",
                ephemeral=True,
            )
            return

        metadata = self.get_metadata(
            message
        )

        if metadata is None:
            await interaction.response.send_message(
                "Metadata review tidak valid.",
                ephemeral=True,
            )
            return

        await interaction.response.defer(
            ephemeral=True,
        )

        added = 0
        skipped = 0
        failed = 0

        processed_sha256 = set()

        for attachment in message.attachments:

            try:

                image_bytes = await attachment.read()

                if not image_bytes:
                    failed += 1
                    continue

                sha256 = calculate_sha256(
                    image_bytes
                )

                if sha256 in processed_sha256:
                    skipped += 1
                    continue

                processed_sha256.add(
                    sha256
                )

                existing = await get_by_sha256(
                    sha256
                )

                if existing:
                    skipped += 1
                    continue

                phash = calculate_phash(
                    image_bytes
                )

                await add_phishing_image(
                    sha256=sha256,
                    phash=phash,
                    discord_user_id=metadata["User ID"],
                    guild_id=metadata.get("Guild ID"),
                    source="discord",
                )

                added += 1

            except Exception as error:

                failed += 1

                print(
                    "[PHISHING DATABASE REVIEW] "
                    f"Gagal memproses {attachment.filename}: {error}"
                )

        if added == 0 and failed > 0:
            await interaction.followup.send(
                f"Tidak ada gambar yang berhasil ditambahkan.\n"
                f"Gagal: {failed} gambar.",
                ephemeral=True,
            )
            return

        for item in self.children:
            item.disabled = True

        embed = (
            message.embeds[0]
            if message.embeds
            else discord.Embed()
        )

        embed.color = discord.Color.green()
        embed.add_field(
            name="Review Status",
            value=(
                f"Approved by {interaction.user.mention}\n"
                f"Added: `{added}`\n"
                f"Skipped: `{skipped}`\n"
                f"Failed: `{failed}`"
            ),
            inline=False,
        )

        await message.edit(
            embed=embed,
            view=self,
        )

        await interaction.followup.send(
            f"Review selesai.\n"
            f"Berhasil ditambahkan: **{added}**\n"
            f"Sudah terdaftar: **{skipped}**\n"
            f"Gagal: **{failed}**",
            ephemeral=True,
        )

    @discord.ui.button(
        label="Reject",
        style=discord.ButtonStyle.danger,
        custom_id="phishing_database_review:reject",
    )
    async def reject(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button,
    ):

        message = interaction.message

        if message is None:
            await interaction.response.send_message(
                "Review message tidak ditemukan.",
                ephemeral=True,
            )
            return

        for item in self.children:
            item.disabled = True

        embed = (
            message.embeds[0]
            if message.embeds
            else discord.Embed()
        )

        embed.color = discord.Color.red()
        embed.add_field(
            name="Review Status",
            value=(
                f"Rejected by {interaction.user.mention}"
            ),
            inline=False,
        )

        await interaction.response.edit_message(
            embed=embed,
            view=self,
        )
