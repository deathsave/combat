Combat by Zaccaria
==================

[![Specs](https://github.com/deathsave/combat/actions/workflows/specs.yml/badge.svg)](https://github.com/deathsave/combat/actions/workflows/specs.yml)

Brought back from the dead by [unrared](https://unrared.com/),
Steve and Josiah. Rescued from the basement by Death Save Pinball Cult.
Thanks to the guys at [FAST](http://fastpinballdev.gdsocial.com/) and the
[Mission Pinball Project](https://github.com/missionpinball) for
all the support.

![DMD Splash](https://github.com/deathsave/combat/raw/main/splash.png)

Running
-------

COMBAT now runs on [vukery](https://github.com/vukery/vukery), an
opinionated departure from MPF. What has moved over so far, and what hasn't
yet, is in [MIGRATION.md](MIGRATION.md).

```console
uv sync                               # install vukery and the test tools
uv run vuk me                         # play it on your computer, with the dashboard
uv run vuk you                        # run the specs
VUK_ENV=production uv run vuk us      # run the real machine
uv run vuk on                         # on the machine: run it from boot, as a service (vuk off stops it)
```

- `config/`: the machine, a file for each part (`switches.yaml`,
  `lights.yaml`, `coils.yaml`, `playfield.yaml`, `game.yaml`, `media.yaml`,
  `sounds.yaml`…, the rest in `machine.yaml`; `vuk it --organize` keeps them
  that way), the dashboard layout (`dashboard.yaml`) and the development and
  production environments;
- `modes/`: the rules, one mode per folder;
- `assets/`: sounds and images;
- `tests/`: the specs.
