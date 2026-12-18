# AULA F75 — keymap configuration. User manual

`aula-f75-polish-config 0.1.0` · USB HID (`258a:010c`) · 18 December 2026

[Polski](aula-f75-polish-config.md) · [English](aula-f75-polish-config.en.md)

This document describes a small, self-contained tool — **aula-f75-polish-config** — that
sets my key layout on the AULA F75 keyboard: the factory **Fn** key (right of the
space bar) acts as **Right Alt (AltGr)**, the **F2** key acts as **Fn**, and
**Fn+2** (after the change: **F2+2**) sends **F2**. The
script also handles lighting (effect palettes and per-key themes, section 11).
It works over the USB cable (wired mode) and needs no third-party Python
libraries and no `aula-f75-hub` project.

## Configuration at a glance

| Layer | Slot | Key (physical) | Factory default | Bytes written | After change |
|---|---|---|---|---|---|
| 0 (base) | 53 | Fn — right of the space bar | Fn | `00 40 00 00` | Right Alt (AltGr) |
| 0 (base) | 18 | F2 | F2 | `0d 00 00 00` | Fn |
| 1 (Fn) | 13 | 2 | Bluetooth pairing (slot 2) | `00 00 00 3b` | F2 |

In other words: the physical **Fn** key (next to the space bar) stops acting as
Fn and becomes **Right Alt (AltGr)**, **Fn** moves to the **F2** key, and **F2**
is sent with **F2+2** (new Fn + 2).

Slots are zero-based (0–127); each slot is 4 bytes. The script changes only
these three entries — the rest of the keymap is left untouched.

## Quick start

```bash
git clone https://github.com/darekmeco/aula-f75-polish-config.git
cd aula-f75-polish-config
poetry install
poetry run aula-f75-polish-config --verify
```

If the keyboard already matches the configuration you will see:

```text
klawiatura: /dev/hidraw4 (wired)
OK — konfiguracja już jest na klawiaturze:
warstwa 0: klawisz Fn [53] = 00 40 00 00, F2 [18] = 0d 00 00 00
warstwa 1: 2 (na warstwie Fn) [13] = 00 00 00 3b
```

Effect palette `static` after changing `red` to `#ff6000`:

```text
$ aula-f75-polish-config palette static
static         red=#ff6000  green  blue  yellow  purple  cyan  white
```

Themes preview in ASCII (`preset --show royal`; the terminal shows the keys on
24-bit colored backgrounds, plain text here):

```text
Motyw: royal — deep purple with gold WASD, arrows, Esc, Enter and Space
Esc           F1    F2     F3    F4      F5    F6    F7      F8      F9    F10   F11    F12
 `      1     2      3     4     5      6     7      8     9     0      -     =     Backspace   Del
   Tab     Q     W      E     R      T     Y     U     I      O     P      [     ]       \      PgUp
   Caps      A     S     D      F     G      H     J     K      L     ;     '        Enter      PgDn
   Shift       Z      X     C      V     B      N     M     ,      .     /       Shift     ^    End
  Ctrl   Win    Alt                     Space                     Fn     Ctrl       <      v     >
```

The exit code is 0. If there is drift, run `poetry run aula-f75-polish-config`
with no flags.

## 1. Requirements

- **Linux** — the script uses `hidraw` and `ioctl`, so it does not run on
  Windows or macOS.
- **Python ≥ 3.10**.
- **USB-C cable** with the switch on the back of the keyboard set to **wired**
  mode. The keyboard enumerates as `258a:010c`.
- **A udev rule** granting the regular user access to the keyboard's
  `/dev/hidrawN` node (feature report `0x06`), e.g. `70-aula-f75.rules` from
  `aula-f75-hub/udev/`. Without it the script reports
  `brak dostępu do /dev/hidrawN` (no access).
- Optionally **Poetry ≥ 2.0** — only to install the `aula-f75-polish-config`
  command.
- **Zero runtime dependencies**: `pyproject.toml` declares an empty
  `dependencies` list; the HID transport uses the standard library `ioctl`
  interface only.

## 2. Installation

```bash
git clone https://github.com/darekmeco/aula-f75-polish-config.git
cd aula-f75-polish-config
poetry install                            # creates the venv and entry point
poetry run aula-f75-polish-config --verify # check without writing
```

User-wide installation (command available from any directory):

```bash
uv tool install .                      # update: uv tool install . --force
aula-f75-polish-config --verify
```

Alternative without installation and without Poetry — run directly from the
project tree:

```bash
./apply-config.py --verify
```

## 3. Modes

| Command | What it does | Exit code |
|---|---|---|
| `aula-f75-polish-config` | reads the state, prints differences, and writes only the layers that differ | 0 = OK, 1 = error |
| `aula-f75-polish-config --dry-run` | prints differences but writes nothing | 0 = OK, 1 = error |
| `aula-f75-polish-config --verify` | writes nothing; checks whether there is drift from the configuration | 0 = match, 1 = drift or error |
| `aula-f75-polish-config --restore` | writes the pages from `page-original.bin` files (see section 5) | 0 = OK, 1 = error |
| `aula-f75-polish-config -h` / `--help` | full help: modes, subcommands, examples | 0 |
| `aula-f75-polish-config palette …` | view, set, `--reset` effect palettes (section 11) | 0 = OK, 1 = error |
| `aula-f75-polish-config effect …` | activate effect 1–34, set brightness/speed/color or `--rgb` (section 11) | 0 = OK, 1 = error |
| `aula-f75-polish-config effects` | list lighting effects and colors (no keyboard needed) | 0 |
| `aula-f75-polish-config preset …` | list or apply a per-key theme; `--show` = ASCII preview, no write (section 11) | 0 = OK, 1 = error |
| `aula-f75-polish-config presets` | list the 23 per-key themes (no keyboard needed) | 0 |

`--dry-run`, `--verify` and `--restore` are mutually exclusive. Subcommands have
their own help: `palette -h`, `effect -h`, `effects -h`, `preset -h`,
`presets -h`. Every command
may also be prefixed with `poetry run`. The script is idempotent: when
everything matches it writes nothing. Before an operation it waits until all
keys are released (up to 5 s) so the firmware does not lose a key-release
event.

## 4. Common scenarios

**After an accidental key change or a factory reset** — just run:

```bash
poetry run aula-f75-polish-config
```

**Check whether the configuration is still on the keyboard** (e.g. in a script or cron):

```bash
poetry run aula-f75-polish-config --verify || poetry run aula-f75-polish-config
```

**Return to the state from before the Fn/RAlt swap** — first make sure you have
the `page-original.bin` files (section 5), then:

```bash
poetry run aula-f75-polish-config --restore
```

## 5. Backup and factory-state restore

`--restore` reads two files:

```text
~/aula-backup/keymap-layer0-page-original.bin
~/aula-backup/keymap-layer1-page-original.bin
```

Each must be exactly 512 bytes with a valid `00 00 5a a5` trailer. **The script
does not create these files** — if they are missing it stops with
`brak pliku przywracania` (missing restore file) and exit code 1; if a file is
corrupt it reports `nieprawidłowy plik przywracania` (invalid restore file).
Both files are validated before any write starts.

It is best to save them **before running the script for the first time**:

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
case the only reliable source of the original is the dump taken before the
first write.

## 6. Write safety

- The script reads the **entire 512-byte page** of each layer (0 and 1) and only
  modifies the bytes of the target slots.
- The write goes over the **cable** as feature report `0x06`, command `0x03`,
  sub = layer, payload 512 bytes.
- After every write it performs a **full-page read-back** and compares byte for
  byte. On mismatch the script automatically restores the previous content (in
  both write modes it restores every layer changed by that operation) and exits
  with code 1. If the rollback itself fails, it prints
  `NIE UDAŁO SIĘ PRZYWRÓCIĆ` (rollback failed) and also exits with code 1.
- Before writing, a copy of the page is saved to
  `~/aula-backup/keymap-layer{N}-before-autofix-YYYYMMDD-HHMMSS.bin`. Copies
  are created **only for layers that are actually written** and only in write
  mode — with `--dry-run`, `--verify` and `--restore` nothing is copied.
- The script waits until all keys are released (up to 5 s) so the firmware does
  not lose a key-release event; after the limit it reports an error.
- In `--restore` mode the source files are
  `~/aula-backup/keymap-layer0-page-original.bin` and
  `keymap-layer1-page-original.bin`; the script does not check whether the
  keyboard matches the target configuration.

## 7. How it works (protocol summary)

Over the cable the keyboard accepts 520-byte Feature reports with ID `0x06`:

```text
[0]=06  [1]=command  [2]=sub (layer)  [3]=00
[4]=01  [5]=00  [6..7]=payload size (LE)  [8..]=payload

read keymap:  command 0x83, sub = 0|1, payload = 512 B
write keymap: command 0x03, sub = 0|1, payload = 512 B
```

A keymap page holds 128 slots of 4 bytes: `[type, modifiers, 0, HID usage]`.
Slot 127 (bytes 508–511) is reserved for the trailer `00 00 5a a5`. In this
configuration: Right Alt is bit `0x40` in the modifiers byte, Fn is type `0x0d`,
and F2 is usage `0x3b`.

## 8. Limitations and notes

- When **F2 acts as Fn**: `F2+2` = F2, `F2+F3` = Alt+Tab.
  **Caution: holding F2+Esc for ~5 s is a factory reset** (formerly Fn+Esc).
- The old `Fn+2` shortcut (Bluetooth slot 2 pairing) is replaced by F2.
  `F2+F2` still sends “mail” from the Fn layer (consumer `0x18A`).
- The F1–F12 row is sometimes hard-wired in firmware: if after writing, F2 does
  not behave like Fn, the firmware ignores that slot — use `--restore`.
- The change lives in the keyboard's flash memory and survives unplugging the
  cable and rebooting the computer.
- After a factory reset (in the original state: Fn+Esc for 5 s) simply run
  `aula-f75-polish-config` again.

## 9. Troubleshooting

| Symptom / message | Cause | What to do |
|---|---|---|
| `brak dostępu do /dev/hidrawN — potrzebna reguła udev` (no access — udev rule needed) | the user lacks permission on the hidraw node | install the udev rule for `258a:010c` (e.g. `70-aula-f75.rules`), reload udev, replug the cable |
| `nie znaleziono konfiguracyjnego interfejsu AULA F75 (258a:010c, feature report 0x06)` (configuration interface not found) | cable not connected, wrong mode, or different model | connect the USB-C cable, set the rear switch to wired |
| `DRYF: konfiguracja nie zgadza się z docelową` (drift) | keys were changed or a reset happened | run `aula-f75-polish-config` with no flags |
| `wygląda na to, że jakiś klawisz jest wciśnięty` (a key appears to be held) | held key or auto-repeat | release all keys and retry |
| `warstwa N: odczyt zwrotny różni się na bajtach …` (read-back mismatch) | firmware did not accept the whole write | the script restores the previous state itself; check the `--verify` result |
| `brak pliku przywracania` (missing restore file) | `~/aula-backup/keymap-layer*-page-original.bin` is missing | create the files as described in section 5 |
| `nieprawidłowy plik przywracania` (invalid restore file) | file is not 512 bytes or has a bad `00 00 5a a5` trailer | recreate it from a valid backup (section 5) |
| `BŁĄD: nie można utworzyć katalogu kopii …` / `nie można zapisać kopii …` (cannot create backup directory / write backup) | no space or permissions for `~/aula-backup` | fix permissions/space and retry; nothing was written |
| `odczyt 0x8a po kablu nie powiódł się` / `odczyt 0x84 …` | firmware busy or `5a a5` magic missing in reply | wait a moment and retry; check the cable and wired mode |
| `klawiatura nie zapisała 0x0a` / `0x06` / `0x04` | read-back differs from what was sent | retry; the lighting was not changed |
| `błąd: nieznany efekt` / `kolor` / `motyw` | typo in a name or number | check `effects`, `palette -h`, `preset -h`, `presets` |
| `efekt ... nie ma ustawienia koloru RGB` | `--rgb` for an effect without its own color (e.g. spectrum, rainbow-wheel) | use `-c` (color 0–7) or pick another effect |
| `numer efektu musi być 1-34` | bad number in `effect` | effects are 1–34; `effects` lists names |
| the Fn key right of the space bar does not act as Right Alt (AltGr) | different state after a reset or manual change | run `aula-f75-polish-config`, then `--verify` |

## 10. Project files and structure

```text
aula-f75-polish-config/
├── pyproject.toml                     # Poetry 2.x, dependencies = [], entry point aula-f75-polish-config
├── poetry.lock
├── apply-config.py                    # wrapper: runs the package from src/ without installing
├── README.md                          # Polish README
├── README.en.md                       # English README
├── THIRD-PARTY-LICENSES.md            # MIT license of code from aula-f75-hub
├── LICENSE                            # BSD 3-Clause
├── docs/
│   ├── build-manual.py                # PDF generator (PL)
│   ├── build-manual-en.py             # PDF generator (EN)
│   ├── aula-f75-polish-config.md             # Polish manual (Markdown)
│   ├── aula-f75-polish-config.en.md          # this document (EN, Markdown)
│   ├── aula-f75-polish-config.pdf            # Polish manual (PDF)
│   └── aula-f75-polish-config.en.pdf         # English manual (PDF)
├── tests/
│   ├── test_cli.py                    # keymap and CLI unit tests (unittest, no hardware)
│   └── test_lighting.py               # palette and theme unit tests (unittest, no hardware)
└── src/aula_f75_polish_config/
    ├── __init__.py
    ├── hid.py                         # 258a:010c discovery, ioctl feature reports, KeyGuard
    ├── keymap.py                      # 512-byte page: read 0x83, write 0x03, WANTED, drift
    ├── layout.py                      # 126-key layout geometry (from aula-f75-hub)
    ├── presets.py                     # 23 per-key themes (from aula-f75-hub)
    ├── lighting.py                    # palettes 0x8A/0x0A, LED 0x84/0x04, per-key 0x86/0x06
    ├── keyboard_art.py                # ASCII keyboard preview (preset --show)
    └── cli.py                         # keymap + effect(s)/palette/preset(s)
```

The tests need neither the keyboard nor access to `hidraw`:

```bash
python3 -m unittest discover -s tests
```

Auxiliary data outside the project: `~/aula-backup/` — page files used by
`--restore` and `before-autofix-*.bin` copies. The script does not create the
`page-original.bin` files (see section 5).

The CLI prints its messages in Polish in both language versions.

## 11. Effect palettes and per-key themes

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

- **Effect palettes** (`0x8A` read / `0x0A` write): 23 palettes (index = effect
  number, 0–22) of 7 RGB colors each. Factory colors are `red, green, blue,
  yellow, purple, cyan, white`; changed ones are shown as `name=#rrggbb`. A write
  sends the 512-byte page with the new 490 palette bytes and the preserved tail
  (including `5a a5` at 506), verifies it by read-back, then re-sends the
  unchanged LED block (`0x04`), also verified. `--reset` restores factory colors
  for all palettes or one selected palette. Named effects (palette index):
  `1` static, `2` breathing, `3` spectrum, `4` ripple-row, `5` raindrops,
  `6` wave, `7` ripple, `8` twinkle, `10` snake, `11` stream, `12` reactive,
  `13` center-wave, `15` rainbow-wheel, `16` waterfall, `17` center-flash;
  indices `0`, `9`, `14`, `18`–`22` are unnamed firmware effects (`hw0`, `hw9`,
  `hw14`, `hw18`–`hw22`). Effect `32` (`custom`) has no palette — it uses the
  per-key table from themes.
- **Effects** (`0x84` read / `0x04` write of the LED block): `effect
  NAME|NUMBER [-b 0-9] [-s 0-4] [-c color|0-7] [--rgb RRGGBB]` activates an
  effect (1–34, byte 10 of the LED block) and sets its slot's
  brightness/speed/color (2 bytes at `58 + 2·(hw−1)`). The write changes only
  the effect byte and the new effect's slot bytes, verified by read-back.
  `--rgb` also replaces the chosen color in that effect's palette. **A palette
  belongs to an effect — a palette color change is visible only when that
  effect is active** (e.g. `effect spectrum`, then `palette 3 blue 123456`). `effects`
  only lists effects and colors (no keyboard needed). Example — `effect spectrum`
  (effect 3), color 2 (`blue`) replaced by `#123456`:

  ```bash
  aula-f75-polish-config effect spectrum
  aula-f75-polish-config palette 3 blue 123456
  ```

  `palette 3` without a color prints a hint with these commands to stderr.
- **Per-key themes** (`0x86` read / `0x06` write): 23 gradient themes from
  `aula-f75-hub` (e.g. `synthwave`, `cyberpunk`, `dracula`, `matrix`, `ocean`,
  `fire`, `galaxy`, `nord`, `catppuccin`, `gruvbox`, `royal`) computed from the
  geometry of 126 keys (80 with LEDs). Applying a theme sets the `custom` effect
  (32) in the LED block (`0x84`/`0x04`, only byte 10 changes) and writes the
  378-byte table R×126, G×126, B×126, verified by read-back. `presets` (or
  `preset` without a name) only lists themes and needs no keyboard. All 23
  themes: synthwave, cyberpunk, dracula, matrix, sunset, volcano, aurora,
  miami-vice, toxic, rainbow, ocean, fire, forest, sakura, frost, vaporwave,
  galaxy, supernova, nord, tokyo-night, catppuccin, gruvbox, royal (full
  descriptions are printed by `presets`).
- `preset --show NAME` draws the keyboard (80 backlit keys) in the terminal in
  the theme colors — no keyboard connection and no write.
- Lighting changes do not create `~/aula-backup/` copies; on read-back mismatch
  the script exits with code 1.
- Source of the palette, theme and geometry code: `aula-f75-hub` (MIT, © 2026
  Baki Akyol) — see `THIRD-PARTY-LICENSES.md`.

## Appendix: sample output

State matching the configuration:

```text
$ poetry run aula-f75-polish-config --verify
klawiatura: /dev/hidraw4 (wired)
OK — konfiguracja już jest na klawiaturze:
warstwa 0: klawisz Fn [53] = 00 40 00 00, F2 [18] = 0d 00 00 00
warstwa 1: 2 (na warstwie Fn) [13] = 00 00 00 3b
```

Example write on drift:

```text
$ poetry run aula-f75-polish-config
klawiatura: /dev/hidraw4 (wired)
warstwa 0: klawisz Fn [53] = 0d 00 00 00, F2 [18] = 00 00 00 3b
warstwa 1: 2 (na warstwie Fn) [13] = 07 00 00 06
  -> do zmiany (warstwa 0): klawisz Fn [53] -> 00 40 00 00 (Right Alt), F2 [18] -> 0d 00 00 00 (Fn)
  -> do zmiany (warstwa 1): 2 (na warstwie Fn) [13] -> 00 00 00 3b (F2)
warstwa 0: zapisana i potwierdzona odczytem
warstwa 1: zapisana i potwierdzona odczytem
końcowy stan: OK
warstwa 0: klawisz Fn [53] = 00 40 00 00, F2 [18] = 0d 00 00 00
warstwa 1: 2 (na warstwie Fn) [13] = 00 00 00 3b
```
