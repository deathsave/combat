"""High score's screens, from MPF's high_score slides (modes/high_score/config/high_score.yaml)."""

from vukery.media.scenes import Scene, Text, scene


@scene
def enter_initials():
    initials = Text("{high_score.initials}", y=0.2, size=0.1, color="ff00ff")

    return Scene(
        Text("MARINAIO {high_score.player}", y=0.9, size=0.1, color="ffff00"),
        Text("{high_score.award}", y=0.7, size=0.1, color="f0f0f0"),
        Text("<  {high_score.letter}  >", y=0.5, size=0.1, color="ff0000"),   # MPF: the text_input
        initials.blinks(every=0.3, fade=True),
    )


@scene
def award():
    name = Text("{high_score.name}", y=0.8, size=0.19, color="00ff00")

    return Scene(
        name.blinks(every=0.05),
        Text("{high_score.value:02,}", y=0.5, size=0.19, color="4040ff"),
        Text("{high_score.award}", y=0.2, size=0.19, color="0000ff"),
    )
