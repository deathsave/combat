Combat by Zaccaria
==================

[![Specs](https://github.com/deathsave/combat/actions/workflows/specs.yml/badge.svg)](https://github.com/deathsave/combat/actions/workflows/specs.yml)

Brought back from the dead by [unrared](https://unrared.com/),
Steve and Josiah. Rescued from the basement by Death Save Pinball Cult.
Thanks to the guys at [FAST](http://fastpinballdev.gdsocial.com/) and the
[Mission Pinball Project](https://github.com/missionpinball) for
all the support.

[![Watch: COMBAT at the Northwest Pinball and Arcade Show, 2017](https://i.ytimg.com/vi/88huQ837KaY/maxres1.jpg)](https://www.youtube.com/watch?v=88huQ837KaY)

▶ [**Watch the story**](https://www.youtube.com/watch?v=88huQ837KaY): Josiah and Steve show COMBAT at
the Northwest Pinball and Arcade Show in 2017, from a $50 find full of mold and rust to a game you can
play again (Nic's Amazing Pinball Channel, 11 minutes).

<span class="gh-only">[**Learn how to play**](https://github.com/deathsave/combat/blob/main/docs/rules.md)</span>

![DMD Splash](https://github.com/deathsave/combat/raw/main/splash.png)

Running
-------

COMBAT now runs on [vukery](https://github.com/vukery/vukery), an
opinionated departure from MPF. What has moved over so far, and what hasn't
yet, is in [MIGRATION.md](https://github.com/deathsave/combat/blob/main/MIGRATION.md).

```console
vuk me                       # play it on your computer, with the dashboard
vuk you                      # run the specs
VUK_ENV=production vuk us    # run the real machine
vuk on                       # on the machine: run it from boot, as a service (vuk off stops it)
```

`vuk` runs the vukery in `uv.lock`, and installs it the first time. Install
`vuk` once with
`uv tool install "vukery @ git+https://github.com/vukery/vukery"`, or put
`uv run` in front of each command instead.

- `config/`: the machine, a file for each part (`switches.yaml`,
  `lights.yaml`, `coils.yaml`, `playfield.yaml`, `game.yaml`, `media.yaml`,
  `sounds.yaml`…, the rest in `machine.yaml`; `vuk it --organize` keeps them
  that way), the dashboard layout (`dashboard.yaml`) and the development and
  production environments;
- `modes/`: the rules, one mode per folder, and what several of them use in
  `modes/shared/` (the colors, the score's screen);
- `assets/`: sounds and images;
- `tests/`: the specs;
- `scripts/screenshots.py`: takes the pictures of the display in
  the rules again, after a screen changes;
- `docs/`: the docs site. `uv run mkdocs serve` shows it on your computer, and
  `uv run mkdocs build --strict` checks it.
