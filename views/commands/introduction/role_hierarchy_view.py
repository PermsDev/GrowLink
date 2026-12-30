import discord


class RoleHierarchyView(discord.ui.View):
    ROLES_PER_PAGE = 20

    def __init__(
        self,
        roles: list[discord.Role],
        original_content: str,
        user_id: int,
    ):
        super().__init__(timeout=300)

        self.roles = roles
        self.original_content = original_content
        self.user_id = user_id
        self.page = 0
        self.showing_roles = False

        self.build_buttons()

    @property
    def total_pages(self) -> int:
        return max(
            1,
            (len(self.roles) + self.ROLES_PER_PAGE - 1)
            // self.ROLES_PER_PAGE,
        )

    def build_buttons(self) -> None:
        self.clear_items()

        if not self.showing_roles:
            button = discord.ui.Button(
                label="View Roles",
                style=discord.ButtonStyle.primary,
            )
            button.callback = self.show_roles
            self.add_item(button)
            return

        back_button = discord.ui.Button(
            label="Back",
            style=discord.ButtonStyle.secondary,
        )
        back_button.callback = self.go_back
        self.add_item(back_button)

        if self.total_pages > 1:
            previous_button = discord.ui.Button(
                label="Previous",
                style=discord.ButtonStyle.secondary,
                disabled=self.page == 0,
            )
            previous_button.callback = self.previous_page
            self.add_item(previous_button)

            next_button = discord.ui.Button(
                label="Next",
                style=discord.ButtonStyle.secondary,
                disabled=self.page >= self.total_pages - 1,
            )
            next_button.callback = self.next_page
            self.add_item(next_button)

    async def interaction_check(
        self,
        interaction: discord.Interaction,
    ) -> bool:
        if interaction.user.id != self.user_id:
            await interaction.response.send_message(
                "You cannot use this interaction.",
                ephemeral=True,
            )
            return False

        return True

    def get_roles_content(self) -> str:
        start = self.page * self.ROLES_PER_PAGE
        end = start + self.ROLES_PER_PAGE

        page_roles = self.roles[start:end]

        role_list = "\n".join(
            f"`{index}.` {role.mention}"
            for index, role in enumerate(
                page_roles,
                start=start + 1,
            )
        )

        return (
            "**Role Hierarchy — Roles Above GrowLink**\n"
            "-# Showing roles whose members' nicknames cannot be changed by GrowLink.\n\n"
            f"of {len(self.roles)} roles.\n\n"
            f"{role_list}\n\n"
            f"-# Page {self.page + 1}/{self.total_pages}"
        )

    async def show_roles(
        self,
        interaction: discord.Interaction,
    ) -> None:
        self.showing_roles = True
        self.page = 0
        await self.update_message(interaction)

    async def go_back(
        self,
        interaction: discord.Interaction,
    ) -> None:
        self.showing_roles = False
        self.page = 0
        await self.update_message(interaction)

    async def previous_page(
        self,
        interaction: discord.Interaction,
    ) -> None:
        self.page = max(0, self.page - 1)
        await self.update_message(interaction)

    async def next_page(
        self,
        interaction: discord.Interaction,
    ) -> None:
        self.page = min(self.total_pages - 1, self.page + 1)
        await self.update_message(interaction)

    async def update_message(
        self,
        interaction: discord.Interaction,
    ) -> None:
        self.build_buttons()

        content = (
            self.get_roles_content()
            if self.showing_roles
            else self.original_content
        )

        await interaction.response.edit_message(
            content=content,
            view=self,
        )