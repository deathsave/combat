# Migrating COMBAT from MPF to vukery

COMBAT ran on the [Mission Pinball Framework](https://missionpinball.org)
0.57. This branch moves it to [vukery](https://github.com/vukery/vukery),
**only as far as vukery can do things today with confidence**. Anything
vukery can't do yet is left out and listed below, so nothing is lost
quietly.

The MPF version is on the `mpf` branch, and in git history before this
branch's first commit.

## What's migrated

| MPF | vukery | Notes |
|---|---|---|
| `config/common/devices/switches.yaml` | `config/switches.yaml` | all 36, numbers and NC types unchanged |
| `config/common/devices/coils.yaml` | `config/coils.yaml` `coils:` | all 14, pulse times and hold powers unchanged |
| `config/common/devices/lights.yaml` | `config/lights.yaml` `lights:` | 106 of the 109, numbers and `grb` types unchanged, except that rings 2 and 3 swap numbers: 2 is the top bumper and 3 the bottom one, as their switches and coils are. Not `l_bumper_1` to `3`: the bumper caps are on the GI, lit all the time; only the rings are wired as lights |
| light tags (`tag_hole_score`) | `config/lights.yaml` `light_groups: hole_score_lanes` | plus `bumper1_ring`, `bumper2_ring`, `bumper3_ring` for the bumper flash |
| `config/common/devices/flippers.yaml` | `config/coils.yaml` `flippers:` | as is: dual-wound, with EOS (main coil cut by EOS, hold coil holds) |
| `ball_devices.yaml` | `config/playfield.yaml` `ball_devices:` | as is: the trough (with its jam switch, jam pulse and timeouts), the shooter lane (`mechanical_eject`; in `vuk me` the ball waits there until you click `s_shooter_lane`), and the gun and missile kickers (entrance switches) |
| the `ball_holds` of `initialize` and `bombs_dropped` | modes `hole_score`, `base` and `bombs_dropped` (`BallHold`) | `missile_hold`, `gun_hold` and `gun_multi`, each on its mode |
| `multiball` mode | mode `multiball` (`Multiball`) | `multi_bombs`, 2 balls, no shoot again; its scoring (bumpers and spinner 10x, the rest 2x) and `multiball_score`, its music (base's stops and comes back at 16 s), the bumper flash and the spinner light |
| `config/common/devices/autofire_coils.yaml` | `config/coils.yaml` `autofire_coils:` | both slingshots, three pop bumpers, the drop target reset (not vukery's `drop_targets:`, see below) |
| `game.yaml` | `config/game.yaml` `game:` | 4 players, 3 balls |
| `variables.yaml` | `player_vars` on the mode each belongs to | `hole_score_count` (`score_level` went with the 250,000 extra ball) |
| `displays.yaml` (`dmd`, 1920×720) | `config/media.yaml` `displays: dmd` | text only (below) |
| `production/{hardware,fast}.yaml` | `config/environments/production.yaml` | the Nano's NET loop (pf3208, pf0804, bb0804) and RGB port |
| `monitor/monitor.yaml` | `config/dashboard.yaml` `playfield:` | 140 positions for `vuk me`; `y` flipped (vukery measures from the bottom) |
| `monitor/playfield.jpg` | `assets/images/playfield.jpg` | `vuk me` draws it as the playfield; the positions from `monitor.yaml` line up with it |
| `images/`, `sounds/` | `assets/images/`, `assets/sounds/` | the attract image isn't kept: MPF only preloaded it, and never showed it, no slide showed it (`Image("attract")` would) |
| `keyboard.yaml` | `config/keyboard.yaml` | grand-prix's keys where the machines share a switch (`l` the shooter lane, `x` tilt, `4` the trough jam, punctuation for pops, slings and spinner); `shift+o` starts game over. `q` (`start_high_score`) is left out: vukery's high score starts as a game ends |
| `high_score` mode (MPF's built-in, configured) | vukery's built-in `HighScore`, customized in `modes/high_score/` | the categories, Italian labels, default tables, 45 s for initials, 4 s per award, and the initials and award screens; the tables are kept in `data/high_scores.yaml` |
| `game_over` mode and the `game_ending` queue relay | mode `game_over` (`will_use_wait_queue`) | every player's score and GAME OVER, with the `high_scores_scroll_dmd` show as four scrolling scenes going round, for as long as its song plays (`high_score_bgm`, once: 92.4 s; MPF: 46 s, while the song played on, twice), or until start. After a high score, it begins once the initials are in, and always after the match (new) |
| `tilt` mode (MPF's built-in, configured) | vukery's built-in `Tilt`, customized in `modes/tilt/` | 3 warnings, 500 ms between them, 5 s to settle; "Pericolo!", "Attenzione, pericolo!" and TILT. `base`'s own `tilt:` section isn't migrated: MPF only read the tilt mode's |
| `playfields.yaml` | `playfields:` | as is: ball search on, 15 s, 250 ms between coils, 10 s between rounds. The ball devices take part with their own `ball_search_order`: the gun 1, the missile 2, the trough 3 |
| `ball_saves.yaml` | mode `base` (`BallSave`) | 10 s from the plunge (MPF: the first playfield switch), a 2 s hurry-up and grace period, one ball |
| the shoot again shows, widget and callout | mode `base` (`modes/base/shoot_again.py`) | the ball save flashes the light while it runs (`light=`, twice as fast in the hurry-up), "Torna in battaglia sailor!" over the score after a save, `ball_saved` |
| `high_score_bgm` | mode `game_over` | game over's song, from its start; game over ends with it. While high scores are entered, `game_sounds` plays `multiball_bgm` instead (new) |
| `sound_system.yaml`, `sounds.yaml`, `sound_pools.yaml` | `config/media.yaml` `sound_system:`, `config/sounds.yaml` | copied as is: three tracks, 37 sounds, 7 pools; the music track's `events_when_*` are left out (nothing listened for them) |
| `sound_player` in `base`, `hole_score`, `flash_score`, `bombs_dropped`, `attract` | each mode's `sounds` table, or `play_sound` where a sound has options (`modes/base/sounds.py` for base's) | the music per ball (`start_at`), a sound per target, the callouts with their delays |
| `config/common/sound_player.yaml` | mode `game_sounds` | the game starting, a second player, the missile kicker |
| attract widgets (`title`, `credit`, `company`) | mode `start_screen`, scene `title` | the title scrolling right, the company pulsating slowly. New: the replay score, today's best and the last game's scores (mode `scoreboard`) |
| game widgets (`current_score`, `player_up`, `ball_count`, `p1_score` to `p4_score`) | mode `base`, scene `score` | the score pulsating fast (at least two digits), "Marinaio N Avanti", "Boccia: N", each player's score in a corner |
| `animations.yaml` (`scroll_right`, `pulsate_fast`, `pulsate_slow`) | `.moves(...)`, `.blinks(..., will_fade=True)` | |
| attract `show_player` | mode `start_screen` | `lane_sweep`, `explosion_sweep`, `target_triplet`, `rollover_swap` (in Python, the same steps), looping between games, and flash score's `bumper_chase` (new: MPF's attract flashed the rings with `bumper_flash`) |
| `initialize`: `hole_score_collect` show at base start | mode `base` | `missile_glow` in `modes/base/shows.py`, the same steps |
| `base` mode: `variable_player`, `event_player`, `bombs` counter | mode `base` | every base score; 5 drop target hits (or the reset switch) post `bombs_complete` |
| `initialize`: drop target reset at ball start | mode `base` | pulses `c_drop_target` as each ball starts, and ignores the bank's switches for the half second MPF waited before starting base: raising it shakes them |
| `initialize`: `spins` and `hole_score` counters, lane `light_player`; `hole_score` mode | mode `hole_score` | advance by inlanes, the target, every 5 spins; up to 10; lane colors; collect 50 / 500 / 5,000 / 50,000 |
| `flash_score` | mode `flash_score` | 15 s; bumpers and spinner 1,000 instead of 100; spinner light; the `bumper_chase` show (new: one ring chases while the other two blink, in turn; MPF flashed all three with `bumper_flash`; the 72 ring LEDs are three light groups) |
| `bombs_dropped` | mode `bombs_dropped` | drops 10,000; torpedo 20,000 and ends; red light; drop targets reset when it ends. More in [Matching the playfield](#matching-the-playfield) |
| `initialize`: `track_score_levels` (an extra ball at 250,000) | vukery's built-in `Replay`, customized in `modes/replay/` | new: an extra ball and the knocker at the replay score, once per game. It starts at 290,000, as on Zaccaria's card, and sets itself (the `replay_auto` setting) |
| `cluster_bombs_a`, `cluster_bombs_b` | mode `cluster_bombs` | one mode taking turns: cluster A (top rollovers 1, 4, 7) then B (2, 3, 5, 6), 8 s each, all ball; lit ones orange, 5,000 instead of 500, posting MPF's `cluster_a_advance_bonus_hit` / `cluster_b_…` for the explosion bonus; the other cluster's fire a near gunshot |
| `initialize`: the `explosion_bonus` counter and `explosion_bonus_advance` show; `explosion_bonus`, `explosion_multiplier` | mode `explosion_bonus` | the advance target and lit cluster bombs count 0 to 10 advances (MPF's counter: 1 to 11), kept in player variables for the bonus; the explosion lights show it (the show's steps, in code: white behind, the newest blue); the gun lights the multiplier (red, 10x) for the ball. As the ball ends, vukery's built-in `Bonus` (`modes/bonus/`) pays it as the bonus esplosione: 1,000 an advance, × 10, not after a tilt (MPF: added straight to the score) |
| (none: COMBAT had no service mode) | vukery's built-in `Maintenance`, customized in `modes/maintenance/` | new: start + both flippers, held, between games (production only). The switch, coil and light tests; adjustments (volume, balls per game, warnings to tilt, free play, the resets); audits (games, balls, play time, high scores). The switch test plays `bullet_ping_pool` as each switch closes |
| `tests/` | `tests/` | a file per feature; `vuk you` |

## Matching the playfield

What's printed on the playfield is what the game does. These are new here, from photos of the
playfield and Zaccaria's instruction card ([Inkochnito](https://www.inkochnito.nl)'s reproduction):

| Printed | Now | Before, and in MPF |
|---|---|---|
| "BONUS BALL 10,000 points when lit" (outlanes) | mode `bonus_ball`: a full missile lane lights one, as on the card. It's 10,000 and an extra ball, once per game, and the slingshots move it from side to side | laser bombs lit both: 1,000, and an extra ball once per game |
| "5,000 POINTS and X10 BONUS SCORE VALUE" (gun) | always 5,000 | 0 during laser bombs |
| "BALL LEAVING HOLE" / "GUN SCORES FLASH SCORE ON BUMPERS" | each one starts the 15 s over | one while it ran did nothing |
| "SAME PLAYER SHOOTS AGAIN when lit" | also lit while the player has an extra ball | the ball save only |
| "SPECIAL when lit" (card: "gives 1 bonus ball") | 20,000, and an extra ball the first time each game | 20,000 |

Where the two leave something open, or disagree:

- **The spinner** advances the missile every 5 spins, as in MPF. The card says it "advances the
  lights", not how often, and a good spin is 20 or more.
- **What moves the lit outlane** isn't on the card ("light alternately"): the slingshots do here.
- **A full lane** pays the playfield's 50,000. The card says 5,000.
- **Balls per game:** there are cards for 3 and for 5. It's 3 here, and the operator can set 5.
- **A match** ("matching last number gives 1 replay") only knocks and says who won: the game is on
  free play. It's vukery's built-in `Match`, customized in `modes/match/`, with `modes/match_won/`.

## What's left out, and why

### Blockers for running the real machine

- **Played on the machine, but not everything yet.** A full three-ball game
  ran on COMBAT's Nano on 2026-11-28 (vukery 0.0.35): the trough, the shooter
  lane, the flippers, the gun kicker and its hold, laser bombs, game over. Not
  yet seen on real hardware: multiball, the missile kicker, ball search, tilt.

### Devices

- **The SmartMatrix RGB DMD** (commented out in the MPF config, and
  `misc/smart_matrix_dmd_teensy_code`): not supported.

### Rules

Every rule is migrated but one: in MPF, 250,000 points gave an extra ball (a replay does now).

### Media

- **Callouts MPF never played:** they were recorded and configured, and play
  here: `extra_ball` (an extra ball), `bombs_full` (laser bombs: shoot the
  gun; MPF: `bonus-full`), `multiball_ready` (the gun locks a ball),
  `multiball_begins` (it lets go), `hole_score_full` (10 advances) and
  `bonus-max` (the bonus full, with its multiplier). `gun_shot_1_sfx` isn't
  played, as in MPF.
- **The callouts are at sea:** `scripts/sea_callouts.py` makes them from the
  dry recordings (in git, at `cac7640`): the voice in the open air, with
  waves behind it. Each is 0.8 seconds longer, so `bombs_full` plays 5
  seconds into laser bombs, after `special_bombs`.
- **Callouts played less than in MPF:** `playfield_active_ball_1` plays
  once per player per game, on their first launch, not each time a ball on
  ball 1 leaves the shooter lane before scoring (a weak plunge rolling back
  repeated it). `hole_score_redeem` plays only for a 5,000 or 50,000
  collect, with its show: the saucer is hit too often to call out each 50.
- **New, the ambience:** `base_ambience`, ocean waves, loops under the music
  while base runs (multiball too), on a track of its own (`ambience`).
- **A fix, not a copy:** MPF's base `sound_player` named
  `s_rollover_advance_hole_score_1` and `_2`, which aren't COMBAT's
  switches, so those gun shots never played. Here they play on
  `s_rollover_advance_hole_1` and `_2`.
- **New, the sonar:** one advance short of the full missile, every 10 seconds a lime green sweep goes up
  the nine lit missile inserts, bottom up, and pings at the saucer (`sonar_ping`, made by
  `scripts/sonar_ping.py`), which flares; and, with every third sweep, the radar on the display for a moment (`assets/videos/radar.mp4`, made by
  `scripts/radar.py`). It stops once the missile's full, collected or the ball's over (mode
  `sonar`). It scores nothing.
- **New, the bonus counted out:** the bonus esplosione, the only end-of-ball bonus on Zaccaria's
  card, is counted on the display and the playfield (vukery's bonus, its steps overridden in
  `modes/bonus/`): the explosion lights go
  out one at a time, a ricochet each (`bullet_ping_pool`), as the points climb; then X10, the
  multiplier light strobing with `gun_explosion_sfx`; then TOTALE, with `explosion_pool`. Both
  flipper buttons hurry it. A replay it wins knocks and calls out: those moved from base to
  `game_sounds`, which runs on after the ball. No other bonus lines: the card has none.
- **New, a high score passed mid-game:** each time a player's score goes past an entry in the main
  high score table (as it was when the game started), its card shows with the ship's horn
  (`ship_horn`), a battleship's mast rising behind it (`assets/videos/ramming_approach.mp4`), then
  the ship rams through, tearing it in three (`ramming.mp4`, `card_*.png`, `hull_tear`), the
  playfield flashing, and the entry's struck out (mode `passing_high_scores`). The champion's is
  gold. Made by `scripts/ramming.py` and `scripts/ramming_sounds.py`. Not for the multiball table
  (a TODO in `modes/high_score/`).
- **A pop bumper that's hit** flashes its ring white, then a light goes around it once
  (mode `bumper_lights`).
- **New shows** for the big moments: flash score strobes the rings and
  spinner (`flash_start`); a 5,000 or 50,000 missile collect launches a
  rocket up the hole score lanes into an explosion (`missile_launch`, twice
  for 50,000), in red during multiball, when it pays double, with the display flashing red
  and X2 (`missile_away_doubled`); laser bombs sweeps a red laser over the top rollovers and the
  explosion lights (`laser_sweep`); multiball flashes everything red and
  white as it starts (`multiball_start`), then the bumper rings turn like
  red alarm beacons until it ends (`alarm`, in place of MPF's
  `bumper_flash`). Two light groups help: `explosions` (from the trough up)
  and `rollover_tops`.
- **Light shows:** all ten are migrated; `explosion_bonus_advance` is code
  in the `explosion_bonus` mode, and the high scores scroll as scenes.
- **Display:**
  - the `color_dmd` effect (the dot-matrix look) and MPF's font styles
    (`big`, `medium`, `small`): vukery draws plain text in its default font;

### Drop targets: not vukery's `drop_targets:`

vukery has MPF's `drop_targets:` and `drop_target_banks:` (0.0.41), but
COMBAT doesn't use them, as its MPF config didn't:

- the five B.O.M.B.S. targets share one switch, `s_drop_target`, which a
  target doesn't always hit as it drops. There's no switch per target;
- `s_drop_target_reset` closes once the whole bank is down, and the
  `drop_target` autofire coil raises it at once, in the Nano (faster than
  software). It's how the game knows the bank was cleared;
- a drop target device only resets what it knows is down. COMBAT pulses
  `c_drop_target` whether or not it knows, at each ball's start and after
  laser bombs, so a half-dropped bank always comes back up.

The autofire coil already takes part in ball search (order 100).

### Other MPF settings

- `named_colors.yaml`, `queue_relay.yaml`, `shots.yaml`, `assets.yaml`
  (preload settings), `machine_vars: master_volume`.
- `old-data/` (MPF audits, high scores, machine variables): removed. vukery
  keeps its high scores in `data/` (git-ignored). `.xubuntu/` (auto-login, the desktop launcher) and `bin/run` are
  gone: `vuk on` sets the machine up and runs the game from boot.
- The MPF test helpers (`death_save_game_testing.py`) and `bin/` scripts.

## Running it

```console
vuk me                       # play it with the dashboard (simulated); installs uv.lock's vukery
vuk you                      # the specs
VUK_ENV=production vuk us    # the real machine
vuk on                       # the real machine, from boot, as a service (vuk off stops it)
```
