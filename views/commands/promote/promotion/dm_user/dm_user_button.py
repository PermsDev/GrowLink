
import asyncio
import discord

from datetime import datetime, timedelta, timezone

from views.commands.promote.promotion.dm_user.dm_user_modal import (
    PromoteDMUserModal,
)


class PromoteDMUserButton(
    discord.ui.DynamicItem[discord.ui.Button],
    template=r"growlink:promote:dm:(?P<submitter_id>\d{15,22}):(?P<promote_type>selling|buying|service|world):(?P<promotion_timestamp>\d{10})",
):

    def __init__(
        self,
        submitter_id: int,
        promote_type: str,
        promotion_date: datetime | None = None,
        *,
        item: discord.ui.Button | None = None,
    ):
        self.submitter_id = submitter_id
        self.promote_type = promote_type

        self.promotion_date = (
            promotion_date or discord.utils.utcnow()
        )

        self.expires_at = (
            self.promotion_date + timedelta(days=7)
        )

        self.expiration_message = None
        self.expiration_task = None

        if item is None:
            item = discord.ui.Button(
                style=discord.ButtonStyle.secondary,
                emoji="📩",
                custom_id=(
                    f"growlink:promote:dm:"
                    f"{self.submitter_id}:"
                    f"{self.promote_type}:"
                    f"{int(self.promotion_date.timestamp())}"
                ),
            )

        super().__init__(item)

    @classmethod
    async def from_custom_id(
        cls,
        interaction: discord.Interaction,
        item: discord.ui.Button,
        match,
    ):
        promotion_date = datetime.fromtimestamp(
            int(match["promotion_timestamp"]),
            tz=timezone.utc,
        )

        return cls(
            submitter_id=int(match["submitter_id"]),
            promote_type=match["promote_type"],
            promotion_date=promotion_date,
            item=item,
        )

    def start_expiration(
        self,
        message: discord.WebhookMessage,
    ):

        self.expiration_message = message

        if (
            self.expiration_task is None
            or self.expiration_task.done()
        ):
            self.expiration_task = asyncio.create_task(
                self.expire_button()
            )

    async def expire_button(self):

        remaining = (
            self.expires_at - discord.utils.utcnow()
        ).total_seconds()

        if remaining > 0:
            await asyncio.sleep(remaining)

        self.item.disabled = True

        if self.expiration_message and self.view:
            try:
                await self.expiration_message.edit(
                    view=self.view
                )

            except discord.HTTPException as error:
                print(
                    f"[Promotion DM] Failed to disable button: "
                    f"{error.status} | {error.code} | {error.text}"
                )

    async def callback(
        self,
        interaction: discord.Interaction,
    ):

        if discord.utils.utcnow() >= self.expires_at:
            self.item.disabled = True

            await interaction.response.send_message(
                "This promotion contact button has expired.",
                ephemeral=True,
            )

            try:
                await interaction.message.edit(
                    view=self.view
                )

            except discord.HTTPException as error:
                print(
                    f"[Promotion DM] Failed to update expired button: "
                    f"{error.status} | {error.code} | {error.text}"
                )

            return

        try:
            submitter = await interaction.client.fetch_user(
                self.submitter_id
            )

        except discord.NotFound:
            await interaction.response.send_message(
                "The promotion owner could not be found.",
                ephemeral=True,
            )
            return

        except discord.HTTPException as error:
            print(
                f"[Promotion DM] Failed to fetch promotion owner: "
                f"{error.status} | {error.code} | {error.text}"
            )

            await interaction.response.send_message(
                "Unable to retrieve the promotion owner. Please try again later.",
                ephemeral=True,
            )
            return

        await interaction.response.send_modal(
            PromoteDMUserModal(
                submitter=submitter,
                promote_type=self.promote_type,
                promotion_date=self.promotion_date,
            )
        )
