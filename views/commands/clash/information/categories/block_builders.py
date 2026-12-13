from views.commands.clash.information.category_helper import add_clash_information


def add_information(embed):
    add_clash_information(
        embed=embed,
        category_key="block_builders",
        category_name="Block Builder",
        anomalized_name="Trowel",
        quest_name="Placing Blocks",
        description=(
            "Earn points by building blocks with GrowTech's special "
            "anomalizing trowels - the better the trowel, the bigger the score!"
        ),
        personal_points=938200,
        guild_points=8912900,
        reliable_points=20,
        pristine_points=80,
        elegant_points=220,
    )
