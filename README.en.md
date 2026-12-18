# AULA F75 — my keymap configuration

[Polski](README.md) · [English](README.en.md)

A self-contained script that applies my key layout to the **AULA F75** keyboard
over USB (wired mode, `258a:010c`):

| Layer | Slot | Key (physical) | Factory default | Bytes written | After change |
|---|---|---|---|---|---|
| 0 (base) | 53 | Fn — right of the space bar | Fn | `00 40 00 00` | Right Alt (AltGr) |
| 0 (base) | 18 | F2 | F2 | `0d 00 00 00` | Fn |
| 1 (Fn) | 13 | 2 | Bluetooth pairing (slot 2) | `00 00 00 3b` | F2 |

In other words: the physical **Fn** key (next to the space bar) stops acting as
Fn and becomes **Right Alt (AltGr)**, **Fn** moves to the **F2** key, and **F2**
is sent with **F2+2** (new Fn + 2).

Slots are zero-based and each slot is 4 bytes. The script changes only these
three entries; the rest of the keymap is left untouched.

The script also handles lighting: **effect palettes** (23 × 7 RGB colors) and
**23 per-key themes** — see [Palettes and themes](#palettes-and-themes).

**Zero runtime dependencies.** It uses only the Python standard library and
`ioctl` `HIDIOCSFEATURE`/`HIDIOCGFEATURE` on `/dev/hidrawN`. No `aula-f75-hub`
or any other library is required.

## Requirements

- **Linux** — the script relies on `hidraw` and `ioctl`, so it does not run on
  Windows or macOS.
- **Python ≥ 3.10**.
- **USB-C cable** and the switch on the back of the keyboard set to **wired**
  mode (the keyboard enumerates as `258a:010c`).
- **A udev rule** granting your user access to the keyboard's hidraw node, e.g.
  `70-aula-f75.rules` from `aula-f75-hub/udev/`. Without it the script reports
  `brak dostępu do /dev/hidrawN` (no access to the device).
- Optionally **Poetry ≥ 2.0** — only if you want the installed
  `aula-f75-polish-config` command.

## Installation

```bash
git clone https://github.com/darekmeco/aula-f75-polish-config.git
cd aula-f75-polish-config
poetry install
poetry run aula-f75-polish-config --verify
```

`pyproject.toml` declares no dependencies (`dependencies = []`), so
`poetry install` only creates the environment and the entry point.

User-wide installation (command available from any directory):

```bash
uv tool install .          # update: uv tool install . --force
```

Without installing and without Poetry — run straight from the project tree:

```bash
./apply-config.py --verify
```

## Usage

```bash
aula-f75-polish-config            # detect drift and write only what is needed
aula-f75-polish-config --dry-run  # show differences, write nothing
aula-f75-polish-config --verify   # write nothing; exit 1 = drift or error
aula-f75-polish-config --restore  # restore the state from before the Fn/RAlt swap
```

`--dry-run`, `--verify` and `--restore` are mutually exclusive.

| Mode | What it does | Exit code |
|---|---|---|
| no flags | writes the layers that differ from the configuration | 0 = OK, 1 = error |
| `--dry-run` | prints differences, writes nothing | 0 = OK, 1 = error |
| `--verify` | checks the state without writing | 0 = matches, 1 = drift or error |
| `--restore` | writes the pages from `page-original.bin` files | 0 = OK, 1 = error |

The script is idempotent: when everything matches, it writes nothing. Before
each operation it waits until all keys are released (up to 5 s) so the firmware
does not lose a key-release event.

Full help (all modes, subcommands, examples): `aula-f75-polish-config -h`, and per
subcommand: `palette -h`, `effect -h`, `effects -h`, `preset -h`, `presets -h`
(e.g. `aula-f75-polish-config effect -h`).

## Palettes and themes

The script also handles lighting (wired only, no dependencies):

```bash
aula-f75-polish-config palette                    # all 23 effect palettes
aula-f75-polish-config palette static             # one palette (name or 0-22)
aula-f75-polish-config palette static red ff6000  # set a color (name/0-6, RRGGBB)
aula-f75-polish-config palette --reset            # factory colors for all palettes
aula-f75-polish-config palette static --reset     # factory colors for one palette
aula-f75-polish-config effects                    # list lighting effects and colors
aula-f75-polish-config effect spectrum            # activate effect spectrum (3)
aula-f75-polish-config effect 2 -b 7 -s 2 -c blue # brightness 0-9, speed 0-4, color 0-7
aula-f75-polish-config effect static --rgb ff6000 # any color in the effect palette
aula-f75-polish-config presets                    # list the 23 per-key themes
aula-f75-polish-config preset synthwave           # apply a theme
aula-f75-polish-config preset --show royal        # keyboard in ASCII in theme colors (no write)
```

- **Effect palettes**: 23 palettes (index = effect number, 0–22) of 7 RGB colors
  each. A changed color is shown as `name=#rrggbb`. Write: `0x0A` (only the 490
  palette bytes; the page tail is kept) and a re-send of the unchanged LED block
  `0x04`, both verified by read-back.
  Named effects and their palette index: `1` `static`, `2` `breathing`,
  `3` `spectrum`, `4` `ripple-row`, `5` `raindrops`, `6` `wave`, `7` `ripple`,
  `8` `twinkle`, `10` `snake`, `11` `stream`, `12` `reactive`, `13` `center-wave`,
  `15` `rainbow-wheel`, `16` `waterfall`, `17` `center-flash`; the other indices
  `0`, `9`, `14`, `18`–`22` are unnamed firmware effects (`hw0`, `hw9`, `hw14`,
  `hw18`–`hw22`). Effect `32` (`custom`) has no palette — it uses the per-key
  table from themes.
- **Effects**: `effect NAME|NUMBER [-b 0-9] [-s 0-4] [-c color|0-7] [--rgb RRGGBB]`
  activates an effect (1–34) and sets its slot's brightness/speed/color (LED
  block: read `0x84`, write `0x04` changing only the effect byte and the new
  effect's slot bytes, verified by read-back). `--rgb` also replaces the chosen
  color in that effect's palette. **A palette belongs to an effect — a palette
  color change is visible only when that effect is active**. Example — the
  `spectrum` effect with color 2 (blue) replaced by `#123456`:

  ```bash
  aula-f75-polish-config effect spectrum        # activates effect 3 on the keyboard
  aula-f75-polish-config palette 3 blue 123456  # changes a color in effect 3's palette
  ```

  `palette 3` without a color only reads the palette and prints a hint with
  these commands to stderr; `effects` prints the effect and color list without
  connecting to the keyboard.
- **Per-key themes**: 23 gradient themes computed from the AULA F75 key geometry:
  `synthwave`, `cyberpunk`, `dracula`, `matrix`, `sunset`, `volcano`, `aurora`,
  `miami-vice`, `toxic`, `rainbow`, `ocean`, `fire`, `forest`, `sakura`, `frost`,
  `vaporwave`, `galaxy`, `supernova`, `nord`, `tokyo-night`, `catppuccin`,
  `gruvbox`, `royal` (full descriptions in `presets` / `presets -h`). Applying one
  sets the `custom` effect (32) in the LED block (`0x04`) and writes the 378-byte
  per-key color table (`0x06`), with read-back verification.
- **ASCII preview**: `preset --show NAME` draws the 80 backlit keys of the
  keyboard in the theme colors in the terminal (24-bit background and contrasting
  foreground), without connecting to or writing the keyboard.

<details>
<summary>Sample <code>preset --show royal</code> preview (without colors)</summary>

```text
Motyw: royal — deep purple with gold WASD, arrows, Esc, Enter and Space
Esc           F1    F2     F3    F4      F5    F6    F7      F8      F9    F10   F11    F12
 `      1     2      3     4     5      6     7      8     9     0      -     =     Backspace   Del
   Tab     Q     W      E     R      T     Y     U     I      O     P      [     ]       \      PgUp
   Caps      A     S     D      F     G      H     J     K      L     ;     '        Enter      PgDn
   Shift       Z      X     C      V     B      N     M     ,      .     /       Shift     ^    End
  Ctrl   Win    Alt                     Space                     Fn     Ctrl       <      v     >
```

</details>
- Lighting changes do not create `~/aula-backup/` copies; palettes can always be
  restored to factory colors with `palette --reset`.
- Palette color names: `red, green, blue, yellow, purple, cyan, white` or `0–6`;
  a color value is `RRGGBB` or `#RRGGBB`.
- Source of the palette, theme and geometry code: `aula-f75-hub` (MIT) — see
  [THIRD-PARTY-LICENSES.md](THIRD-PARTY-LICENSES.md).
- Full lists of effects, palettes and themes are printed by `palette -h`,
  `palette` (read from the keyboard) and `presets` (no keyboard needed).

## Write safety

- Reads and writes cover the **whole 512-byte page** of a layer; only the bytes
  of the three slots listed above are modified.
- After every write the script performs a **full read-back** and compares the
  page byte for byte. If the firmware accepted the write only partially, the
  script restores the previous content itself (every layer changed by that
  operation) and exits with code 1. If the rollback itself fails, it prints
  `NIE UDAŁO SIĘ PRZYWRÓCIĆ` (rollback failed).
- Before changing a layer, a copy of its page is saved to
  `~/aula-backup/keymap-layer{N}-before-autofix-YYYYMMDD-HHMMSS.bin`.
  Copies are created **only for layers that are actually written** — with
  `--dry-run`, `--verify` and `--restore` nothing is copied.
- `--restore` does **not** create its source files. If they are missing it
  stops with `brak pliku przywracania` (missing restore file), and if a file is
  corrupt with `nieprawidłowy plik przywracania` (invalid restore file) — always
  with exit code 1.

## Backup and factory-state restore

`--restore` reads two files:

```text
~/aula-backup/keymap-layer0-page-original.bin
~/aula-backup/keymap-layer1-page-original.bin
```

Each must be exactly 512 bytes with a valid `00 00 5a a5` trailer. Both files
are validated before anything is written. Save them **before running the script
for the first time**:

<details>
<summary>Save the keyboard's original pages (run once, before the first write)</summary>

```bash
python3 - <<'PY'
import sys
from pathlib import Path

sys.path.insert(0, "src")
from aula_f75_polish_config.hid import HidTransport
from aula_f75_polish_config.keymap import read_page

backup = Path.home() / "aula-backup"
backup.mkdir(exist_ok=True)
t = HidTransport()
try:
    for layer in (0, 1):
        path = backup / f"keymap-layer{layer}-page-original.bin"
        if path.exists():
            print(f"saved already, skipping: {path}")
            continue
        path.write_bytes(read_page(t, layer))
        print(f"saved: {path}")
finally:
    t.close()
PY
```

</details>

If you already ran the script without that copy, you can recreate the
`page-original.bin` files from the **oldest** `before-autofix-*.bin` backups:

```bash
cd ~/aula-backup
for n in 0 1; do
  cp "$(ls -tr keymap-layer$n-before-autofix-*.bin | head -1)" \
     "keymap-layer$n-page-original.bin"
done
```

A `before-autofix` copy holds the state **before** the change, so the oldest
copy matches the state before the first write. Exception: if the first run did
not write a given layer (there was no drift), no copy was made for it — in that
case the dump taken before the first write (section above) is the reliable
source.

## Documentation

- [docs/aula-f75-polish-config.en.md](docs/aula-f75-polish-config.en.md) — full English manual
- [docs/aula-f75-polish-config.en.pdf](docs/aula-f75-polish-config.en.pdf) — English manual as PDF
- [docs/aula-f75-polish-config.md](docs/aula-f75-polish-config.md) — Polish manual
- [docs/aula-f75-polish-config.pdf](docs/aula-f75-polish-config.pdf) — Polish manual as PDF

Rebuild the PDFs with `python3 docs/build-manual.py` (PL) and
`python3 docs/build-manual-en.py` (EN). Requires system `reportlab` and DejaVu
fonts.

## Project structure

```text
pyproject.toml                           # Poetry 2.x, entry point aula-f75-polish-config
poetry.lock
apply-config.py                          # wrapper: runs the package from src/ without installing
README.md                                # Polish README
README.en.md                             # this file (English)
THIRD-PARTY-LICENSES.md                  # MIT license of code from aula-f75-hub
docs/                                    # PL/EN manual (Markdown + PDF) and generators
src/aula_f75_polish_config/__init__.py
src/aula_f75_polish_config/hid.py        # hidraw discovery, ioctl feature reports, KeyGuard
src/aula_f75_polish_config/keymap.py     # 512-byte page: read 0x83 / write 0x03, WANTED, drift
src/aula_f75_polish_config/layout.py     # 126-key layout geometry (from aula-f75-hub)
src/aula_f75_polish_config/presets.py    # 23 per-key themes (from aula-f75-hub)
src/aula_f75_polish_config/lighting.py   # palettes 0x8A/0x0A, LED 0x84/0x04, per-key 0x86/0x06
src/aula_f75_polish_config/keyboard_art.py # ASCII keyboard preview (preset --show)
src/aula_f75_polish_config/cli.py        # keymap + effect(s)/palette/preset(s) subcommands
tests/test_cli.py                        # keymap and CLI unit tests (unittest, no hardware)
tests/test_lighting.py                   # palette and theme unit tests (unittest, no hardware)
```

## Tests

The tests need neither the keyboard nor access to `hidraw`:

```bash
python3 -m unittest discover -s tests
```

## Troubleshooting

| Message | Cause | Fix |
|---|---|---|
| `nie znaleziono konfiguracyjnego interfejsu AULA F75` | cable unplugged, wrong mode or a different model | connect the USB-C cable and set the switch to **wired** |
| `brak dostępu do /dev/hidrawN` | no udev rule for `258a:010c` | install the udev rule, reload it and reconnect the cable |
| `wygląda na to, że jakiś klawisz jest wciśnięty` | a key is held or auto-repeat is active | release all keys and run again |
| `brak pliku przywracania` | `~/aula-backup/keymap-layer*-page-original.bin` is missing | create the files as described above |
| `nieprawidłowy plik przywracania` | file is not 512 bytes or has a bad `00 00 5a a5` trailer | recreate it from a valid backup |
| `BŁĄD: nie można utworzyć katalogu kopii` / `nie można zapisać kopii` | no space or permissions for `~/aula-backup` | fix permissions/space and retry; nothing was written |
| `DRYF: konfiguracja nie zgadza się z docelową` | keys were changed or the keyboard was reset | run the script with no flags |
| `odczyt 0x8a po kablu nie powiódł się` / `odczyt 0x84 …` | firmware busy, or `5a a5` magic missing in reply | wait a moment and retry; make sure the cable is connected in wired mode |
| `klawiatura nie zapisała 0x0a` / `0x06` / `0x04` | read-back differs from what was sent | retry; the lighting was not changed |
| `błąd: nieznany efekt` / `kolor` / `motyw` | typo in a name or number | check the lists: `effects`, `palette -h`, `preset -h`, `presets` |
| `efekt ... nie ma ustawienia koloru RGB` | `--rgb` for an effect without its own color (e.g. spectrum, rainbow-wheel) | use `-c` (color 0-7) or pick another effect |
| `numer efektu musi być 1-34` | bad number in `effect` | effects are 1–34; `effects` lists names |

The CLI prints its messages in Polish in both README versions.

## Notes

- After a factory reset (in the original state: **Fn+Esc for 5 s**) run plain
  `aula-f75-polish-config` — it restores the configuration from the table.
- When F2 acts as Fn: `F2+2` = F2, `F2+F3` = Alt+Tab, and **`F2+Esc` for 5 s**
  is the factory reset.
- The F1–F12 row is sometimes hard-wired in firmware: if `F2` does not work as
  Fn, the firmware ignores slot 18 — fall back to `--restore`.
- The settings live in the keyboard's memory and survive unplugging the cable
  and rebooting the computer.

## License

BSD 3-Clause — see the [LICENSE](LICENSE) file for details. Code ported from
`aula-f75-hub` is MIT-licensed — see
[THIRD-PARTY-LICENSES.md](THIRD-PARTY-LICENSES.md).
