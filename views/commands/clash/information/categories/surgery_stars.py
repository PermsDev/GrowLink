from views.commands.clash.information.category_helper import add_clash_information


def add_information(embed):
    add_clash_information(
        embed=embed,
        category_key="surgery_stars",
        category_name="Surgery Stars",
        anomalized_name="Bone Saws",
        quest_name="Successful Surgeries",
        description=(
            "Earn points by completing surgeries with GrowTech's special anomalizing bone saws - the better the bone saw, the bigger the score!"
        ),
        personal_points=1655900,
        guild_points=15731050,
        reliable_points=1500,
        pristine_points=6200,
        elegant_points=20000,
    )
