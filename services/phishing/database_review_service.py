
from io import BytesIO

import discord

from views.phishing.phishing_database_review_view import (
    PhishingDatabaseReviewView,
)


PHISHING_DATABASE_REVIEW_CHANNEL_ID = 1572198004734173335


async def send_phishing_database_review(
    bot: discord.Client,
    message: discord.Message,
    result: dict,
    images: list[tuple[str, bytes]],
    guild_name: str,
    guild_id: int | None,
    channel_name: str,
    channel_id: int,
):

    channel = bot.get_channel(
        PHISHING_DATABASE_REVIEW_CHANNEL_ID
    )

    if channel is None:

        try:
            channel = await bot.fetch_channel(
                PHISHING_DATABASE_REVIEW_CHANNEL_ID
            )

        except Exception as error:

            print(
                "[PHISHING DATABASE REVIEW] "
                f"Gagal mengambil channel: {error}"
            )
            return

    if not isinstance(channel, discord.TextChannel):

        print(
            "[PHISHING DATABASE REVIEW] "
            "Channel bukan TextChannel."
        )
        return

    embed = discord.Embed(
        title="🔍 Full Phishing Image Review",
        description=(
            "Semua gambar pada pesan ini terdeteksi sebagai phishing.\n"
            "Tinjau gambar sebelum menyetujuinya masuk ke database."
        ),
        color=discord.Color.orange(),
    )

    embed.add_field(
        name="Server",
        value=guild_name,
        inline=False,
    )

    embed.add_field(
        name="Guild ID",
        value=str(guild_id or 0),
        inline=True,
    )

    embed.add_field(
        name="Channel",
        value=f"#{channel_name}",
        inline=True,
    )

    embed.add_field(
        name="Channel ID",
        value=str(channel_id),
        inline=True,
    )

    embed.add_field(
        name="User",
        value=message.author.mention,
        inline=True,
    )

    embed.add_field(
        name="User ID",
        value=str(message.author.id),
        inline=True,
    )

    embed.add_field(
        name="Original Message ID",
        value=str(message.id),
        inline=True,
    )

    details = []

    for index, detection in enumerate(
        result["results"],
        start=1,
    ):

        matched_id = (
            detection.matched_image_id
            if detection.matched_image_id is not None
            else "Tidak ada"
        )

        details.append(
            f"**Image {index}**\n"
            f"Similarity: `{detection.similarity:.2f}%`\n"
            f"Matched ID: `{matched_id}`"
        )

    embed.add_field(
        name="Detection Results",
        value="\n\n".join(details),
        inline=False,
    )

    files = []

    for index, (filename, image_bytes) in enumerate(
        images,
        start=1,
    ):

        extension = (
            filename.rsplit(".", 1)[-1]
            if "." in filename
            else "png"
        )

        files.append(
            discord.File(
                BytesIO(image_bytes),
                filename=(
                    f"database_review_{message.id}_"
                    f"{index}.{extension}"
                ),
            )
        )

    view = PhishingDatabaseReviewView()

    review_message = await channel.send(
        embed=embed,
        files=files,
        view=view,
    )

    print(
        "[PHISHING DATABASE REVIEW] "
        f"Review sent | "
        f"Guild: {guild_name} | "
        f"User ID: {message.author.id} | "
        f"Original Message: {message.id} | "
        f"Review Message: {review_message.id}"
    )
