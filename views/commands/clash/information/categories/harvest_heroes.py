from views.commands.clash.information.category_helper import add_clash_information


def add_information(embed):
    add_clash_information(
        embed=embed,
        category_key="harvest_heroes",
        category_name="Harvest Heroes",
        anomalized_name="Scythe",
        quest_name="Harvest Trees",
        description=(
            "Earn points by harvesting things with GrowTech's special anomalizing scythes - the better the scythe, the bigger the score!"
        ),
        personal_points=938200,
        guild_points=8912900,
        reliable_points=20,
        pristine_points=80,
        elegant_points=220,
    )
