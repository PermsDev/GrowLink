from views.commands.clash.information.category_helper import add_clash_information


def add_information(embed):
    add_clash_information(
        embed=embed,
        category_key="fishing_fanatics",
        category_name="Fishing Fanatic",
        anomalized_name="Anomarod",
        quest_name="Catching Fish",
        description=(
            "Earn points by catching fish with GrowTech's special anomalizing rods - the better the rod, the bigger the score!"
        ),
        personal_points=4690800,
        guild_points=44562600,
        reliable_points=3400,
        pristine_points=15700,
        elegant_points=42800,
    )
