from views.commands.clash.information.category_helper import add_clash_information


def add_information(embed):
    add_clash_information(
        embed=embed,
        category_key="block_bashers",
        category_name="Block Basher",
        anomalized_name="Hammer",
        quest_name="Punching Blocks",
        description=(
            "Earn points by hitting things with GrowTech's special "
            "anomalizing hammers - the better the hammer, the bigger the score!"
        ),
        personal_points=828000,
        guild_points=7866000,
        reliable_points=8,
        pristine_points=50,
        elegant_points=170,
    )
