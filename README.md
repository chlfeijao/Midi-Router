# Midi-Router
Free and simple MIDI router in HTML. One file, runs offline in Google Chrome (or Edge) using Web MIDI.

**Open `index.html` in Chrome and allow "MIDI devices".**

## Features (Rev. 2.0)
- MIDI IN on the left, MIDI OUT on the right: drag a cable from a source to a destination (MIDI-OX style).
- Per-cable options: output channel, transpose, block Clock / SysEx / Aftertouch / Program Change / Pitch Bend.
- **MIDI file player** (.mid format 0/1, .rmi): play, pause, stop, seek (Program/CC/Pitch Bend chase), loop, tempo 25–200%, SysEx inside the file on/off.
- **SysEx sender** (.syx, or the SysEx extracted from a .mid), with manufacturer detection, time estimate, progress and cancel. Can also be sent right before playback through the player's cables.
- **Send profiles per output**, so slow synths receive SysEx safely:

| Profile | Pause after each SysEx | Speed | Source |
|---|---|---|---|
| Generic | 0 ms | 100% | — |
| Roland D-50 / D-550 | 40 ms | 100% | Roland: ≥ 20 ms between packets (+ margin) |
| Roland JV / XP line | 30 ms | 100% | Roland: ~20 ms between DT1 packets |
| Waldorf microQ | 60 ms | 100% | conservative starting value |
| Kawai K3 / K3M | 120 ms | 50% | conservative starting value |
| Yamaha AN1x | 100 ms | 100% | conservative starting value |
| Alesis Ion | 100 ms | 100% | conservative starting value |

- Per-output queue keeps message order; the player waits while a destination is still receiving SysEx (needed for firmware updates distributed as .mid).
- Worker-based timer (keeps timing with the tab in the background), PANIC button, notes released on stop/seek, only one active window at a time.

Limitation: Chrome does not accept a single SysEx message split in pieces, so pacing is applied between messages, not inside one.

## Versions
| Rev. | Date | Changes |
|---|---|---|
| 2.0 | 2026-12-13 | MIDI file player, SysEx sender, per-synth send profiles, ordered output queue, background timer, narrow-layout fix |
| 1.1 | 2026-11-02 | Cable patchbay (MIDI IN / MIDI OUT), larger text |
| 1.0 | 2026-11-02 | First version, button routing |

Previous revisions are kept in [`versions/`](versions/).

## Project notes and tests
- [`docs/NOTAS.md`](docs/NOTAS.md) — architecture, send-timing rules, profile sources, open items (Portuguese).
- [`tests/`](tests/) — headless Chrome tests with simulated MIDI ports (Playwright for Python).

This repository ends at Rev. 2.0. Rev. 3 (merged with an ASIO recorder) continues in a separate repository.
