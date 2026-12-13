"""Progress slides: whatever builds up as it's hit (the explosion bonus, B.O.M.B.S., the missile)
shows how far it's got, over the score, for a moment after each hit.

A slide is the feature's name, a row of plates lit like the playfield's
inserts (one per step), and what it's worth now. A mode with one mixes in
``Progress`` and calls ``show_progress()`` on each hit; its scenes.py makes
the slide with ``progress_slide()``. The plates and the caption are
published as {<mode>.progress_<n>_color}, _text and {<mode>.progress_caption}.
"""

from vukery.media.scenes import Scene, Text

from .theme import CREAM, DARK, DIM, GOLD, backdrop, text_on

SECONDS = 2.0                      # up for this long after the last hit
ROW_LEFT, ROW_RIGHT = 0.06, 0.94   # the plates' row, across the display
LETTERS = {1: 0.5, 2: 0.32, 3: 0.24}      # a label's size on its plate, by its length


def progress_slide(mode, title, labels):
    """The slide for ``mode``'s progress: ``title``, then a plate per label."""
    step = (ROW_RIGHT - ROW_LEFT) / len(labels)
    plates = []

    for number, label in enumerate(labels, start=1):
        value = f"{mode}.progress_{number}"
        text = Text(label, size=LETTERS[len(label)], color=f"{{{value}_text}}")
        plate = Scene(text, background=f"{{{value}_color}}")

        plates.append(
            plate.placed(
                x=ROW_LEFT + step * (number - 0.5),
                y=0.47,
                width=step * 0.9,
                height=0.24,
            ),
        )

    heading = Text(title, y=0.8, size=0.17, color=GOLD)
    caption = Text(f"{{{mode}.progress_caption}}", y=0.15, size=0.13, color=CREAM)

    return Scene(backdrop(), heading, *plates, caption)


class Progress:
    """Mixed into a mode whose feature builds up."""

    def show_progress(self, slide, colors, caption):
        """Light the plates (a color each, or None for unlit), say ``caption``, and show the slide
        for SECONDS (from now: another hit keeps it up)."""
        values = {"progress_caption": caption}
        for number, color in enumerate(colors, start=1):
            values |= {
                f"progress_{number}_color": color or DARK,
                f"progress_{number}_text": text_on(color) if color else DIM,
            }
        self.publish(**values)

        # just above the mode's own scenes, and gone again after a moment
        self.show_scene(slide, priority=1)
        self.delay("progress", SECONDS, lambda: self.remove_scene(slide))
