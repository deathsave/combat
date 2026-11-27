# Migrating COMBAT from MPF to vukery

COMBAT ran on the [Mission Pinball Framework](https://missionpinball.org)
0.57. This branch moves it to [vukery](https://github.com/vukery/vukery),
**only as far as vukery can do things today with confidence**. Anything
vukery can't do yet is left out and listed below, so nothing is lost
quietly.

The MPF version is still in git history (before this branch's first
commit) and in the original `deathsave/combat` repo.

## What's migrated

| MPF | vukery | Notes |
|---|---|---|
| `config/common/devices/switches.yaml` | `config/machine.yaml` `switches:` | all 36, numbers and NC types unchanged |
| `config/common/devices/coils.yaml` | `coils:` | all 14, pulse times and hold powers unchanged |
| `config/common/devices/lights.yaml` | `lights:` | all 109, numbers and `grb` types unchanged |
| light tags (`tag_hole_score`) | `light_groups: hole_score_lanes` | plus `bumper1_ring`, `bumper2_ring`, `bumper3_ring` for the bumper flash |
| `config/common/devices/flippers.yaml` | `flippers:` | as is: dual-wound, with EOS (main coil cut by EOS, hold coil holds) |
| `bd_trough` | `ball_devices: bd_trough` | 2 balls, the eject coil, `trough, home, drain`, ejecting to the shooter lane |
| `bd_shooter_lane` | `ball_devices: bd_shooter_lane` | `mechanical_eject: true`; in `vuk me` the ball waits there after start until you click `s_shooter_lane` |
| `config/common/devices/autofire_coils.yaml` | `autofire_coils:` | both slingshots, three pop bumpers, the drop target reset |
| `game.yaml` | `game:` | 4 players, 3 balls |
| `variables.yaml` | `player_vars:` | `score_level`, `hole_score_count` |
| `displays.yaml` (`dmd`, 1920×720) | `displays: dmd` | text only (below) |
| `production/{hardware,fast}.yaml` | `config/environments/production.yaml` | the Nano's NET loop (pf3208, pf0804, bb0804) and RGB port |
| `monitor/monitor.yaml` | `config/dashboard.yaml` `playfield:` | 140 positions for `vuk me`; `y` flipped (vukery measures from the bottom) |
| `monitor/playfield.jpg` | `assets/images/playfield.jpg` | `vuk me` draws it as the playfield; the positions from `monitor.yaml` line up with it |
| `images/`, `sounds/` | `assets/images/`, `assets/sounds/` | the attract image is kept for later (scenes don't show images yet) |
| `keyboard.yaml` | `config/keyboard.yaml` | copied as is: 19 keys for switches; `o` starts game over. `q` (`start_high_score`) does nothing: vukery's high score starts as a game ends |
| `high_score` mode (MPF's built-in, configured) | vukery's built-in `HighScore`, customized in `modes/high_score/` | the categories, Italian labels, default tables, 45 s for initials, 4 s per award, and the initials and award screens; the tables are kept in `data/high_scores.yaml` |
| `game_over` mode and the `game_ending` queue relay | mode `game_over` (`use_wait_queue`) | every player's score and GAME OVER for 46 s, or until start; the `high_scores_scroll_dmd` show as four scrolling scenes |
| `tilt` mode (MPF's built-in, configured) | vukery's built-in `Tilt`, customized in `modes/tilt/` | 3 warnings, 500 ms between them, 5 s to settle; "Pericolo!", "Attenzione, pericolo!" and TILT. `base`'s own `tilt:` section isn't migrated: MPF only read the tilt mode's |
| `playfields.yaml` | `playfields:` | as is: ball search on, 15 s, 250 ms between coils, 10 s between rounds. The trough keeps its `ball_search_order: 3`; the gun and missile kickers (orders 1 and 2) take part from the `kickers` mode |
| `ball_saves.yaml` | `ball_saves:` | as is: 10 s from the first playfield switch, a 2 s hurry-up and grace period, one ball |
| the shoot again shows, widget and callout | mode `base` (`modes/base/shoot_again.py`) | the light blinks while the save runs (faster in the hurry-up), "Torna in battaglia sailor!" over the score after a save, `ball_saved` |
| `high_score_bgm` | mode `game_sounds` | from high score to the end of game over, as MPF's machine-wide `sound_player` did |
| `sound_system.yaml`, `sounds.yaml`, `sound_pools.yaml` | `config/sounds.yaml` | copied as is: three tracks, 37 sounds, 7 pools; the music track's `events_when_*` are left out (nothing listened for them) |
| `sound_player` in `base`, `hole_score`, `flash_score`, `bombs_dropped`, `attract` | `play_sound` in those modes (`modes/base/sounds.py` for base's) | the music per ball (`start_at`), a sound per target, the callouts with their delays |
| `config/common/sound_player.yaml` | mode `game_sounds` | the game starting, a second player, the missile kicker |
| attract widgets (`title`, `credit`, `company`) | mode `start_screen`, scene `title` | the title scrolling right, "Saved by:", the company pulsating slowly; MPF's named colors |
| game widgets (`current_score`, `player_up`, `ball_count`, `p1_score` to `p4_score`) | mode `base`, scene `score` | the score pulsating fast (at least two digits), "Marinaio N Avanti", "Boccia: N", each player's score in a corner |
| `animations.yaml` (`scroll_right`, `pulsate_fast`, `pulsate_slow`) | `.moves(...)`, `.blinks(..., fade=True)` | |
| attract `show_player` | mode `start_screen` | `hole_score_lane_sweep`, `explosion_sweep`, `target_triplet`, `rollover_top_swap` (copied as is) and `bumper_flash`, looping between games |
| `initialize`: `hole_score_collect` show at base start | mode `base` | `modes/base/hole_score_collect.yaml`, copied as is |
| `base` mode: `variable_player`, `event_player`, `bombs` counter | mode `base` | every base score; 5 drop target hits (or the reset switch) post `bombs_complete` |
| `initialize`: drop target reset at ball start | mode `base` | pulses `c_drop_target` as each ball starts |
| `initialize`: `spins` and `hole_score` counters, lane `light_player`; `hole_score` mode | mode `hole_score` | advance by inlanes, the target, every 5 spins; up to 10; lane colors; collect 50 / 500 / 5,000 / 50,000 |
| `flash_score` | mode `flash_score` | 15 s; bumpers and spinner 1,000 instead of 100; spinner light; the `bumper_flash` show (its 72 ring LEDs as three light groups) |
| `bombs_dropped` | mode `bombs_dropped` | drops 10,000; torpedo 20,000 and ends; red lights; outlane extra ball once per game; drop targets reset when it ends |
| `initialize`: `track_score_levels` | mode `score_levels` | extra ball and knocker at 250,000, once |
| `bd_gun`, `bd_missile` ejects (`ball_holds` release after 1 s) | mode `kickers` | pulses the kicker coil 1 s after its switch closes |
| `tests/` | `tests/test_combat.py` | 88 specs for everything above; `uv run vuk you` |

## What's left out, and why

### Blockers for running the real machine

- **vukery's FAST Nano support has never run COMBAT.** It passes MPF's own
  FAST tests against mock boards; the first real run is still to come.

### Devices

- **`bd_gun` and `bd_missile` ball devices.** vukery only has troughs. The
  `kickers` mode kicks the ball out a second after the switch closes, but
  doesn't confirm the eject or retry it, as MPF's ball devices do.
- **Trough extras:** `jam_switch: s_trough_jam`, `eject_coil_jam_pulse`,
  `eject_timeouts` (the shooter lane's too), `debug`.
  `s_trough_jam` is an ordinary switch.
- **The SmartMatrix RGB DMD** (commented out in the MPF config, and
  `misc/smart_matrix_dmd_teensy_code`): not supported.

### Rules

- **Multiball** (`multiball` mode): the gun lock (`ball_holds` in
  `initialize` and `bombs_dropped`), 2-ball multiball, flash score all
  multiball, 2x scoring, and the double hole score award.
  `bombs_dropped` doesn't end when multiball does.
- **Cluster bombs** (`cluster_bombs_a`, `cluster_bombs_b`): the timed
  rollover lights that advance the explosion bonus.
- **Explosion bonus** and **explosion multiplier**: the end-of-ball bonus
  needs an end-of-ball bonus sequence, which vukery doesn't have yet.
- **Multiball score** (`multiball_score` player variable).

### Media

- **Sound for rules that aren't migrated yet:** the multiball music and
  callouts, and cluster bombs' machine guns.
  `extra_ball` and `hole_score_full` were never played in MPF either.
- **A fix, not a copy:** MPF's base `sound_player` named
  `s_rollover_advance_hole_score_1` and `_2`, which aren't COMBAT's
  switches, so those gun shots never played. Here they play on
  `s_rollover_advance_hole_1` and `_2`.
- **Light shows for rules that aren't migrated yet:**
  `explosion_bonus_advance` (the explosion bonus). The other nine are
  migrated, the high scores scroll as scenes.
- Multiball's `bumper_flash` (multiball isn't migrated).
- **Display:**
  - the `color_dmd` effect (the dot-matrix look) and MPF's font styles
    (`big`, `medium`, `small`): vukery draws plain text in its default font;
  - the attract image.

### Other MPF settings

- `named_colors.yaml`, `queue_relay.yaml`, `shots.yaml`, `assets.yaml`
  (preload settings), `machine_vars: master_volume`.
- `old-data/` (MPF audits, high scores, machine variables) and `.xubuntu/`
  (the MPF desktop launcher) are left as they were, unused.
- The MPF test helpers (`death_save_game_testing.py`) and `bin/` scripts.

## Running it

```console
uv sync                               # installs vukery v0.0.29 and the test tools
uv run vuk me                         # play it with the dashboard (simulated)
uv run vuk you                        # the specs
VUK_ENV=production uv run vuk us      # the real machine (first run still to come)
```
