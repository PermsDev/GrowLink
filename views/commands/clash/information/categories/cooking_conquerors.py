from views.commands.clash.information.category_helper import add_clash_information


def add_information(embed):
    add_clash_information(
        embed=embed,
        category_key="cooking_conquerors",
        category_name="Cooking Conqueror",
        anomalized_name="Rolling Pin",
        quest_name="Cooking Foods",
        description=(
            "Earn points by cooking meals with GrowTech's special "
            "anomalizing rolling pins - the better the rolling pin, the bigger the score!"
        ),
        personal_points=1885000,
        guild_points=15731050,
        reliable_points=5500,
        pristine_points=22000,
        elegant_points=70000,
    )
