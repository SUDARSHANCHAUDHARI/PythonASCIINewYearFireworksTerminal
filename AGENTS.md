# PythonASCIINewYearFireworksTerminal Repository Instructions

## Scope

PythonASCIINewYearFireworksTerminal is a single Python script, `fireworks.py`, that draws New Year fireworks over a city and a river in a terminal with 24-bit ANSI colour, plus its tests in `test_fireworks.py`. It needs Python 3.9 or later, uses only the standard library and has no build step. Do not add third-party packages, a `requirements.txt`, a packaging setup or a curses dependency unless the project owner explicitly asks.

## Behavior contracts

- The simulation is a port of the block between `SIM-START` and `SIM-END` in `ThreeJS/ThreeJSASCIINewYearFireworks/index.html`: same seed, layout and timing. If one changes, change the other. The `test_matches_the_web_page*` tests compare against fixed counts, so a change on the web page alone does not make them fail.
- `SEED` = 2027, `HORIZON` = 0.72, `GRAVITY` = 0.28. Burst types are peony, willow, ring and crackle. The river shows a dimmer mirror image of the sparks.
- The finale lasts `FINALE_S` = 8 s and launches shells every 0.08-0.23 s instead of every 0.5-1.6 s.
- Keys: `F` finale, `Space` pause. Options: `--finale`, `--t N` (seconds to run before `--frame` prints, default 4, at most 60).
- A terminal cell is two square pixels, one above the other, drawn with the ramp ` .,:-~=+*vxo%#&W@`. The last line of the terminal is the status line.
- `--frame` prints one plain-text frame and exits 0. The live mode needs a terminal on stdin and stdout; without one it exits 2 with `fireworks.py: needs an interactive terminal (use --frame for plain text)`. Bad arguments also exit 2.
- `Q`, `Esc` and `Ctrl-C` exit 0. `SIGTERM` and `SIGHUP` exit 143 and 129. Every one of these restores the terminal first: colours reset, cursor shown, alternate screen left, and the saved terminal mode put back.
- Arrow keys and other escape sequences are ignored, so they do not quit the app.
- The live mode sleeps 1/15 s between frames and follows terminal resizes.
- Keep the current look. Change it only when asked, one part at a time.

## Verification

Run the tests before committing:

```sh
python3 -B -m unittest -v   # 22 tests, about 10 seconds
python3 -B fireworks.py --frame   # exit 0, one plain-text frame
```

Run the tests in the foreground. As a shell background job (`&`) the `Ctrl-C` test fails, because background jobs ignore `SIGINT`. The tests drive the live mode in a pseudo-terminal, but they do not judge the look; ask the owner to run `python3 fireworks.py` and confirm it.

## Repository safety

- Use `SUDARSHANCHAUDHARI <sunny.sudarshan@gmail.com>` for Git operations.
- Stage files explicitly; do not use `git add .`.
- Never commit `.env*`, credentials, private keys, host-local state, or generated caches.
- Do not add GitHub Actions workflows.
