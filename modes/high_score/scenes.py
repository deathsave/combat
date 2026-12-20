"""High score's screens, from MPF's high_score slides (modes/high_score/config/high_score.yaml)."""

from vukery.media.scenes import Scene, Text, scene

from ..shared.theme import CREAM, GOLD, ORANGE, PINK, SKY, backdrop  # the cabinet's colors


@scene
def enter_initials():
    initials = Text("{high_score.initials}", y=0.2, size=0.1, color=PINK)

    return Scene(
        backdrop(),
        Text("MARINAIO {high_score.player}", y=0.9, size=0.1, color=GOLD),
        Text("{high_score.award}", y=0.7, size=0.1, color=CREAM),
        Text("<  {high_score.letter}  >", y=0.5, size=0.1, color=ORANGE),   # MPF: the text_input
        initials.blinks(every=0.3, will_fade=True),
    )


@scene
def award():
    name = Text("{high_score.name}", y=0.8, size=0.16, color=GOLD)

    return Scene(
        backdrop(),
        name.blinks(every=0.05),
        Text("{high_score.value:02,}", y=0.5, size=0.16, color=CREAM),
        Text("{high_score.award}", y=0.2, size=0.16, color=SKY),
    )
