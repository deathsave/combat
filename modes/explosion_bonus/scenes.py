"""The explosion bonus's progress slide: what it's worth so far, 1K to 10K."""

from vukery.media.scenes import scene

from ..shared.progress import progress_slide

LABELS = [f"{thousands}K" for thousands in range(1, 11)]   # 1,000 to 10,000, to fit


@scene
def explosion_progress():
    return progress_slide("explosion_bonus", "BONUS ESPLOSIONE", LABELS)
