from views.commands.clash.information.category_helper import add_clash_information


def add_information(embed):
    add_clash_information(
        embed=embed,
        category_key="speedy_splicers",
        category_name="Speedy Splicers",
        anomalized_name="Cultivators",
        quest_name="Splicing Seeds",
        description=(
            "Earn points by splicing seeds with GrowTech's special anomalizing cultivators - the better the cultivator, the bigger the score!"
        ),
        personal_points=938200,
        guild_points=8912900,
        reliable_points=20,
        pristine_points=80,
        elegant_points=220,
    )
