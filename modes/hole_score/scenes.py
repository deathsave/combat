"""The missile's progress slide: the ten hole score lanes, in their colors."""

from vukery.media.scenes import scene

from ..base.progress import progress_slide

LABELS = [str(number) for number in range(1, 11)]


@scene
def missile_progress():
    return progress_slide("hole_score", "MISSILE LAUNCH", LABELS)
